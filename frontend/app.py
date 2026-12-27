
import streamlit as st
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from backend.vector_rag import vector_rag
from backend.graph_rag import graph_rag
from backend.hybrid_rag import hybrid_rag


st.set_page_config(
    page_title="TNAU Hybrid RAG",
    page_icon="🌾",
    layout="wide"
)

st.title("🌾 TNAU Hybrid RAG")
st.caption("Agricultural Scheme Information Assistant")

st.divider()

st.subheader("Retrieval Settings")

col1, col2 = st.columns(2)

with col1:
    vector_enabled = st.toggle(
        "Vector Database (FAISS)",
        value=True
    )

with col2:
    graph_enabled = st.toggle(
        "Graph RAG (Neo4j)",
        value=False
    )

st.divider()

st.subheader("Ask Your Question")

question = st.text_area(
    "Enter your agricultural question:",
    placeholder="Example: What schemes are available for paddy farmers?"
)

if st.button("Generate Answer", type="primary"):

    if not question.strip():
        st.warning("Please enter a question.")

    elif not vector_enabled and not graph_enabled:
        st.warning("Please enable at least one retrieval option.")

    else:
        with st.spinner("Searching TNAU information..."):

            try:
                if vector_enabled and graph_enabled:
                    answer = hybrid_rag(question)
                    mode = "Hybrid RAG"

                elif vector_enabled:
                    answer = vector_rag(question)
                    mode = "Vector RAG"

                else:
                    answer = graph_rag(question)
                    mode = "Graph RAG"

                st.success(f"{mode} completed successfully")

                st.subheader("Answer")
                st.markdown(answer)

            except Exception as error:
                st.error(f"Error: {error}")

st.divider()

st.caption(
    "Powered by FAISS | Neo4j Aura | LangChain | OpenAI"
)
