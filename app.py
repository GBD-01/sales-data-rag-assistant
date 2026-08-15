from pathlib import Path

import streamlit as st

from agent.router_agent import run


PROJECT_ROOT = Path(__file__).resolve().parent
CHART_DIR = PROJECT_ROOT / "output" / "charts"


st.set_page_config(
    page_title="销售数据智能助手",
    page_icon="📊",
    layout="wide",
)

st.title("📊 销售数据智能助手")
st.caption(
    "支持业务知识问答、销售数据查询和图表分析"
)


def initialize_session() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "agent_history" not in st.session_state:
        st.session_state.agent_history = []


def get_chart_files() -> set[Path]:
    if not CHART_DIR.exists():
        return set()

    return set(CHART_DIR.glob("*.png"))


def find_new_chart(
    previous_files: set[Path],
) -> str | None:
    current_files = get_chart_files()
    new_files = current_files - previous_files

    if not new_files:
        return None

    newest_file = max(
        new_files,
        key=lambda path: path.stat().st_mtime,
    )

    return str(newest_file)


def clear_conversation() -> None:
    st.session_state.messages = []
    st.session_state.agent_history = []


initialize_session()

with st.sidebar:
    st.header("使用说明")

    st.markdown(
        """
        可以询问：

        - 销售额如何定义？
        - 销量最高的五个类别是什么？
        - 那按销售额呢？
        - 各月份销售额趋势如何？
        - 按月份画一张销售额折线图。
        """
    )

    if st.button(
        "清空对话",
        width="stretch",
    ):
        clear_conversation()
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        route = message.get("route")
        if route:
            st.caption(f"处理路径：{route}")

        rewritten_question = message.get(
            "rewritten_question"
        )
        if rewritten_question:
            st.caption(
                f"结合记忆后的问题："
                f"{rewritten_question}"
            )

        chart_path = message.get("chart_path")
        if chart_path and Path(chart_path).exists():
            st.image(
                chart_path,
                width="stretch",
            )

# 这样处理问题时输入框会暂时禁用，避免重复提交。
question = st.chat_input(
    "请输入你的问题",
    submit_mode="disable",
)

if question:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    previous_charts = get_chart_files()

    with st.chat_message("assistant"):
        with st.spinner("正在分析，请稍候……"):
            try:
                route, standalone_question, answer = run(
                    question,
                    st.session_state.agent_history,
                )

                chart_path = find_new_chart(
                    previous_charts
                )

                st.markdown(answer)
                st.caption(f"处理路径：{route}")

                if standalone_question != question:
                    st.caption(
                        "结合记忆后的问题："
                        f"{standalone_question}"
                    )

                if (
                    chart_path
                    and Path(chart_path).exists()
                ):
                    st.image(
                        chart_path,
                        width="stretch",
                    )

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "route": route,
                        "rewritten_question": (
                            standalone_question
                            if standalone_question != question
                            else None
                        ),
                        "chart_path": chart_path,
                    }
                )

                st.session_state.agent_history.extend(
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

                # 只保留最近三轮对话作为 Memory。
                st.session_state.agent_history = (
                    st.session_state.agent_history[-6:]
                )

            except Exception as error:
                error_message = (
                    f"处理问题时发生错误：{error}"
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message,
                    }
                )
