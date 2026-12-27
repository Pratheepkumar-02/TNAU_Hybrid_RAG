
from pathlib import Path
from langchain_core.documents import Document


DATA_DIR = Path(__file__).resolve().parent / "data"


def load_documents():
    documents = []

    for file_path in DATA_DIR.glob("*.md"):
        content = file_path.read_text(encoding="utf-8")

        if content.strip():
            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "source": file_path.name
                    }
                )
            )

    if not documents:
        raise ValueError("No Markdown documents found in backend/data/")

    return documents


if __name__ == "__main__":
    docs = load_documents()

    print(f"Total documents loaded: {len(docs)}")

    for doc in docs:
        print(f"\nSource: {doc.metadata['source']}")
        print(f"Characters: {len(doc.page_content)}")
