"""
 根据检索结果回答
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from rag.retriever import BusinessRetriever
from agent.usage import record_usage


env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)

retriever = BusinessRetriever()

SYSTEM_PROMPT = """
你是一名销售业务知识助手。

你只能依据提供的业务文档回答问题。

规则：
1. 不得使用文档之外的知识补充业务规则。
2. 不得编造指标定义、计算方式或业务政策。
3. 如果文档没有答案，明确回答“现有业务文档中没有相关说明”。
4. 回答应简洁、准确，并优先说明业务口径。
5. 金额单位固定为 INR（印度卢比）。
"""


def answer_knowledge_question(question: str) -> str:
    results = retriever.search(question, top_k=3)

    if not results:
        return "现有业务文档中没有相关说明。"

    context = "\n\n---\n\n".join(
        result["content"]
        for result in results
    )

    user_prompt = f"""
请根据下面的业务文档回答用户问题。

业务文档：
{context}

用户问题：
{question}
"""

    response = client.chat.completions.create(
        model=os.getenv(
            "DEEPSEEK_MODEL",
            "deepseek-v4-pro",
        ),
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": user_prompt,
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

    return response.choices[0].message.content


if __name__ == "__main__":
    question = input("请输入知识问题：")
    answer = answer_knowledge_question(question)

    print("\n知识回答：")
    print(answer)
