"""

"""

import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from agent.data_agent import ask
from agent.knowledge_agent import answer_knowledge_question
from agent.usage import record_usage


env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)

MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-pro")

ROUTER_PROMPT = """
你是一个问题路由器。

请把用户问题分类为以下一种类型：

1. knowledge
询问业务定义、指标口径、字段含义、计算规则或业务说明。

示例：
- 销售额如何定义？
- 默认是否排除取消订单？
- 销量和订单数量有什么区别？
- 数据中的金额是什么货币？
- 客单价如何计算？

2. data
需要查询数据库中的实际数值、排名、趋势、对比或统计结果。

示例：
- 总销售额是多少？
- 销售额最高的五个类别是什么？
- 各州销售额分别是多少？
- 每个月的销售趋势如何？
- B2B 与非 B2B 的客单价有什么差异？

只返回 JSON：

{"route": "knowledge"}

或者：

{"route": "data"}

3. clarify
用户问题依赖缺失的上下文，无法独立确定分析对象，需要追问用户。

示例：
- 那按销售额呢？
- 它的销量呢？
- 上个月呢？
- 换成那个地区呢？

当这些问题没有可用的对话历史时，返回：

{"route": "clarify"}
"""

REWRITE_PROMPT = """
你负责结合对话历史，把用户最新问题改写成一个完整、独立的问题。

规则：
1. 补全“那销售额呢”“它呢”“上个月呢”等省略信息。
2. 必须保留用户原意，不得增加新的分析要求。
3. 如果最新问题已经完整，原样返回。
4. 只返回改写后的问题，不要解释。
5. 当用户使用“那按某指标呢”“换成某指标呢”这类追问时，表示用新指标替换上一轮指标，不要同时保留新旧两个指标。

示例：
对话历史：用户询问“销量最高的五个商品类别是什么？”
最新问题：“那按销售额呢？”
正确改写：“销售额最高的五个商品类别是什么？”
错误改写：“销量最高的五个商品类别按销售额排名是什么？”

6. 除非用户明确要求比较两个指标，否则独立问题中只保留用户最新指定的指标。
"""

METRIC_TERMS = (
    "销售额",
    "销量",
    "订单数量",
    "订单数",
    "客单价",
)


def _rewrite_markers(text: str) -> set[str]:
    markers = {
        term
        for term in METRIC_TERMS
        if term in text
    }
    markers.update(re.findall(r"\d+", text))
    markers.update(re.findall(r"前[一二三四五六七八九十]+", text))
    markers.update(re.findall(r"Top[- ]?\d+", text, flags=re.IGNORECASE))
    return markers


def validate_rewrite(
    original_question: str,
    rewritten_question: str,
) -> bool:
    """确保改写保留最新问题明确表达的指标和数量。"""
    original_markers = _rewrite_markers(original_question)
    rewritten_markers = _rewrite_markers(rewritten_question)

    if not original_markers.issubset(rewritten_markers):
        return False

    original_metrics = {
        term
        for term in METRIC_TERMS
        if term in original_question
    }
    rewritten_metrics = {
        term
        for term in METRIC_TERMS
        if term in rewritten_question
    }

    return not original_metrics or rewritten_metrics == original_metrics


def rewrite_question(
    question: str,
    history: list[dict],
) -> str:
    if not history:
        return question

    recent_history = history[-6:]

    history_text = "\n".join(
        f"{message['role']}：{message['content']}"
        for message in recent_history
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": REWRITE_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    f"对话历史：\n{history_text}\n\n"
                    f"最新问题：\n{question}"
                ),
            },
        ],
        temperature=0,
        extra_body={
            "thinking": {
                "type": "disabled",
            }
        },
    )
    record_usage(response)

    rewritten = response.choices[0].message.content
    return rewritten.strip()


def classify_question(question: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": ROUTER_PROMPT,
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        temperature=0,
        response_format={"type": "json_object"},
        extra_body={
            "thinking": {
                "type": "disabled",
            }
        },
    )
    record_usage(response)

    content = response.choices[0].message.content
    result = json.loads(content)
    route = result.get("route")

    if route not in {
        "knowledge",
        "data",
        "clarify",
    }:
        raise ValueError(f"未知路由类型：{route}")

    return route


def run(
    question: str,
    history: list[dict],
) -> tuple[str, str, str]:
    standalone_question = rewrite_question(
        question,
        history,
    )

    if not validate_rewrite(
        question,
        standalone_question,
    ):
        return (
            "clarify",
            standalone_question,
            "问题改写后可能改变了你的指标或筛选条件，"
            "请重新明确说明要分析的指标和对象。",
        )

    route = classify_question(standalone_question)

    if route == "clarify":
        answer = (
            "当前没有足够的对话上下文。"
            "请说明你想按销售额分析什么，"
            "例如“销售额最高的五个商品类别是什么？”"
        )
    elif route == "knowledge":
        answer = answer_knowledge_question(
            standalone_question
        )
    else:
        answer = ask(standalone_question)

    return route, standalone_question, answer


def main() -> None:
    history = []

    print("销售数据智能助手已启动。")
    print("输入 exit 退出，输入 clear 清空记忆。")

    while True:
        question = input("\n用户：").strip()

        if not question:
            continue

        if question.lower() == "exit":
            print("会话已结束。")
            break

        if question.lower() == "clear":
            history.clear()
            print("会话记忆已清空。")
            continue

        try:
            route, standalone_question, answer = run(
                question,
                history,
            )

            print(f"\n问题类型：{route}")

            if standalone_question != question:
                print(
                    "结合记忆后的问题："
                    f"{standalone_question}"
                )

            print("\n助手：")
            print(answer)

            history.extend(
                [
                    {
                        "role": "用户",
                        "content": question,
                    },
                    {
                        "role": "助手",
                        "content": answer,
                    },
                ]
            )

            # 只保留最近三轮对话。
            history = history[-6:]

        except Exception as error:
            print(f"\n处理失败：{error}")


if __name__ == "__main__":
    main()
