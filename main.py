from dotenv import load_dotenv

load_dotenv()

import streamlit as st

from src.agent import create_shopping_agent
from src.database import initialize_database

st.set_page_config(page_title="Shopping Assistant", page_icon="🛒", layout="centered")


SAMPLE_QUESTIONS = [
    "Find organic honey under $20 with a 4.5 rating or higher.",
    "Show me the highest-rated organic snacks.",
    "Find olive oil under $18.",
    "Order Organic Raw Honey.",
]


@st.cache_resource
def setup_database() -> None:
    initialize_database()


@st.cache_resource
def get_agent():
    return create_shopping_agent()


def message_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict) and isinstance(block.get("text"), str)
        )
    return str(content)


setup_database()

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    if st.button("＋ New chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pop("pending_prompt", None)
        st.rerun()

    st.markdown("### Try asking")
    for index, question in enumerate(SAMPLE_QUESTIONS):
        if st.button(question, key=f"sample_{index}", use_container_width=True):
            st.session_state.pending_prompt = question
            st.rerun()

st.title("Shopping Assistant")
st.caption("Find products by what matters to you, then ask me to place an order.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if not st.session_state.messages:
    st.info("Ask about products, prices, ratings, or organic options.")

prompt = st.chat_input("What are you shopping for?")
if prompt is None:
    prompt = st.session_state.pop("pending_prompt", None)

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Looking through the catalog..."):
            conversation = [
                {"role": message["role"], "content": message["content"]}
                for message in st.session_state.messages
            ]
            result = get_agent().invoke({"messages": conversation})
            answer = message_text(result["messages"][-1].content)
            st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
