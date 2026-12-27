
from pathlib import Path
from dotenv import load_dotenv

from langchain_community.vectorstores import FAISS
from backend.embeddings import get_embeddings

load_dotenv()

VECTORSTORE_DIR = Path(__file__).resolve().parent / "faiss_index"


def get_vectorstore():
    if not VECTORSTORE_DIR.exists():
        raise FileNotFoundError(
            "FAISS database not found. Run backend.vectorstore first."
        )

    return FAISS.load_local(
        str(VECTORSTORE_DIR),
        get_embeddings(),
        allow_dangerous_deserialization=True
    )


def vector_search(question, k=4):
    vectorstore = get_vectorstore()

    results = vectorstore.similarity_search(
        question,
        k=k
    )

    return results


def vector_rag(question):
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate

    documents = vector_search(question)

    if not documents:
        return "No relevant information found in the TNAU documents."

    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    prompt = ChatPromptTemplate.from_template("""
You are an agricultural information assistant.

Answer the question using only the provided TNAU document context.
If the answer is unavailable, clearly say so.
Do not invent scheme details or assume historical schemes are currently active.
Mention the source document when possible.

Context:
{context}

Question:
{question}

Answer:
""")

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    chain = prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    return response.content


if __name__ == "__main__":
    question = input("Ask about TNAU schemes: ")

    answer = vector_rag(question)

    print("\nVector RAG Answer:\n")
    print(answer)
