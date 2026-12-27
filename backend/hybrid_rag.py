
from langchain_openai import ChatOpenAI
from backend.vector_rag import vector_search
from backend.graph_rag import graph_search


def remove_duplicate_schemes(graph_results):
    """Remove duplicate graph records using scheme name."""

    unique_schemes = {}

    for record in graph_results:
        name = record.get("scheme", "").strip().lower()

        if name and name not in unique_schemes:
            unique_schemes[name] = record

    return list(unique_schemes.values())


def hybrid_rag(question):

    # Step 1: Vector retrieval
    vector_results = vector_search(question)

    vector_context = "\n\n".join(
        doc.page_content for doc in vector_results
    )

    # Step 2: Graph retrieval
    graph_results = graph_search(question)

    # Step 3: Remove duplicate graph records
    graph_results = remove_duplicate_schemes(graph_results)

    graph_context = "\n\n".join(
        f"""
Scheme: {record.get('scheme', 'Unknown')}
Region: {record.get('region', 'Unknown')}
Government: {record.get('government', 'Unknown')}
Category: {record.get('category', 'Unknown')}
Description: {record.get('description', '')}
Source: {record.get('source', 'Unknown')}
"""
        for record in graph_results
    )

    # Step 4: Check retrieval results
    if not vector_context.strip() and not graph_context.strip():
        return "No relevant information found."

    # Step 5: Combine both contexts
    combined_context = f"""
VECTOR DATABASE RESULTS:
{vector_context}

KNOWLEDGE GRAPH RESULTS:
{graph_context}
"""

    # Step 6: Generate final answer
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    prompt = f"""
You are a TNAU agricultural information assistant.

Answer the user's question using the retrieved information.

Instructions:
- Combine relevant information from both retrieval sources.
- Avoid repeating the same scheme.
- Use scheme names, regions and government details from the records.
- Explain benefits only when explicitly supported by the context.
- Do not invent scheme details.
- Do not assume historical schemes are currently active.
- Mention the source documents where possible.
- If the two sources provide conflicting information, mention the conflict.
- If information is unavailable, clearly say so.

Context:
{combined_context}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)

    return response.content


if __name__ == "__main__":

    question = input("Ask about TNAU schemes: ")

    answer = hybrid_rag(question)

    print("\nHybrid RAG Answer:\n")
    print(answer)
