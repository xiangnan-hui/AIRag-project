
import os, time, base64
import streamlit as st
from rag import RagService
from knowledge_base import KnowledgeBaseService
import config_data as config

st.set_page_config(
    page_title="RAG Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_css():
    if os.path.exists("style.css"):
        with open("style.css","r",encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

@st.cache_resource
def get_rag():
    return RagService()

@st.cache_resource
def get_kb():
    return KnowledgeBaseService()

rag = get_rag()
kb = get_kb()

if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role":"assistant",
        "content":"👋 欢迎使用企业级 RAG Assistant，请开始提问。"
    }]

def export_chat():
    text = "\n\n".join(
        [f'{m["role"]}: {m["content"]}' for m in st.session_state.messages]
    )
    os.makedirs("export", exist_ok=True)
    path = "export/chat_history.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path

with st.sidebar:
    st.markdown("## 🤖 RAG Assistant")
    st.success("🟢 服务运行中")
    st.info("🧠 模型：Qwen")
    st.info(f"📚 知识库：{config.collection_name}")

    music_on = st.toggle("🎵 背景音乐")
    if music_on and os.path.exists("music/bgm.mp3"):
        audio_file = open("music/bgm.mp3", "rb")
        audio_bytes = audio_file.read()
        st.audio(audio_bytes, format="audio/mp3", loop=True)

    st.divider()
    st.subheader("📄 上传知识库")
    upload = st.file_uploader("上传 txt 文件", type=["txt"])

    if upload is not None:
        text = upload.getvalue().decode("utf-8")
        with st.spinner("导入知识库中..."):
            result = kb.upload_by_str(text, upload.name)
            st.success(result)

    st.divider()
    st.subheader("⚡ 快捷问题")
    quick_questions = [
        "帮我总结知识库",
        "我的身高180推荐尺码",
        "知识库里有什么内容"
    ]
    for q in quick_questions:
        if st.button(q, use_container_width=True):
            st.session_state["quick_prompt"] = q

    st.divider()

    if st.button("🗑 清空聊天", use_container_width=True):
        st.session_state.messages = [{
            "role":"assistant",
            "content":"聊天记录已清空。"
        }]
        st.rerun()

    path = export_chat()
    with open(path, "rb") as f:
        st.download_button(
            "📥 导出聊天",
            f,
            file_name="chat_history.txt",
            mime="text/plain",
            use_container_width=True
        )

st.markdown('<div class="hero">🚀 企业级 RAG Assistant</div>', unsafe_allow_html=True)
st.caption("DeepSeek 风格 · Streamlit + LangChain + Chroma")

if len(st.session_state.messages) <= 1:
    cols = st.columns(3)
    prompts = [
        "我的身高180有什么推荐？",
        "总结一下知识库",
        "推荐适合我的尺码"
    ]
    for c,p in zip(cols,prompts):
        if c.button(p, use_container_width=True):
            st.session_state["quick_prompt"] = p

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("输入你的问题...")
if st.session_state.get("quick_prompt"):
    prompt = st.session_state.pop("quick_prompt")

if prompt:
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        try:
            stream = rag.chain.stream(
                {"input": prompt},
                config.session_config
            )

            for chunk in stream:
                text = chunk.content if hasattr(chunk, "content") else str(chunk)
                full_response += text
                placeholder.markdown(full_response + "▌")
                time.sleep(0.015)

            placeholder.markdown(full_response)

        except Exception as e:
            full_response = f"❌ 错误：{e}"
            st.error(full_response)

    st.session_state.messages.append({
        "role":"assistant",
        "content": full_response
    })
