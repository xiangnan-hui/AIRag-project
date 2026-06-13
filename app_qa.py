
import streamlit as st
from rag import RagService
import config_data as config


# -----------------------------
# 页面配置（必须放最前）
# -----------------------------
st.set_page_config(
    page_title="尝尝咸淡-RAG",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# 自定义CSS（美化）
# -----------------------------
st.markdown("""
<style>
    .main-title {
        font-size: 38px;
        font-weight: bold;
        color: #4A90E2;
        text-align: center;
    }

    .sub-title {
        text-align: center;
        color: gray;
        margin-bottom: 20px;
    }

    .status-card {
        background-color: #f5f7fa;
        padding: 12px;
        border-radius: 12px;
        margin-bottom: 12px;
        border: 1px solid #ddd;
    }

    .stChatMessage {
        border-radius: 14px;
        padding: 10px;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# 标题
# -----------------------------
st.markdown(
    '<div class="main-title">🤖 尝尝咸淡 RAG Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">企业级知识库问答系统 · Streamlit + LangChain + Chroma</div>',
    unsafe_allow_html=True
)

# -----------------------------
# 初始化
# -----------------------------
if "message" not in st.session_state:
    st.session_state["message"] = [
        {
            "role": "assistant",
            "content": "👋 你好，我是智能客服助手，请问有什么可以帮助你？"
        }
    ]


@st.cache_resource
def get_rag():
    return RagService()


rag = get_rag()

# -----------------------------
# 左侧边栏
# -----------------------------
with st.sidebar:

    st.header("⚙️ 系统状态")

    st.success("✅ RAG 服务运行中")

    st.info(f"📚 知识库：{config.collection_name}")

    st.info("🧠 模型：Qwen")

    st.divider()

    st.subheader("📝 项目说明")

    st.caption("""
    本系统基于：

    - LangChain
    - ChromaDB
    - DashScope Embedding
    - Streamlit

    实现企业知识库智能问答。
    """)

    st.divider()

    if st.button("🗑 清空聊天记录", use_container_width=True):
        st.session_state["message"] = [
            {
                "role": "assistant",
                "content": "👋 聊天记录已清空，请重新开始提问。"
            }
        ]
        st.rerun()

# -----------------------------
# 显示历史消息
# -----------------------------
for message in st.session_state["message"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------------
# 用户输入
# -----------------------------
prompt = st.chat_input("请输入你的问题...")

if prompt:

    # 用户消息
    st.session_state["message"].append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    ai_res_list = []

    with st.chat_message("assistant"):

        with st.spinner("🤔 AI正在思考中..."):

            res_stream = rag.chain.stream(
                {"input": prompt},
                config.session_config
            )

            def capture(generator, cache_list):
                for chunk in generator:

                    # 防止 AIMessageChunk 报错
                    text = (
                        chunk.content
                        if hasattr(chunk, "content")
                        else str(chunk)
                    )

                    cache_list.append(text)
                    yield text

            response = st.write_stream(
                capture(res_stream, ai_res_list)
            )

    # 保存消息历史
    st.session_state["message"].append({
        "role": "assistant",
        "content": response
    })

