from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.document_loader import load_documents
from backend.embeddings import get_embeddings


VECTORSTORE_DIR = Path(__file__).resolve().parent / "faiss_index"


def create_vectorstore():
    # Load Markdown documents
    documents = load_documents()

    print(f"Loaded documents: {len(documents)}")

    # Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)

    print(f"Total chunks created: {len(chunks)}")

    # Generate embeddings
    embeddings = get_embeddings()

    # Create FAISS database
    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    # Save FAISS database
    vectorstore.save_local(str(VECTORSTORE_DIR))

    print("FAISS Vector Database created successfully!")
    print(f"Saved location: {VECTORSTORE_DIR}")

    return vectorstore


if __name__ == "__main__":
    create_vectorstore()