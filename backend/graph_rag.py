
import os
import re

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from backend.graph_store import get_neo4j_driver

load_dotenv()

DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

STOPWORDS = {
    "what", "which", "where", "when", "who",
    "are", "is", "the", "a", "an", "and",
    "or", "for", "to", "of", "in", "on",
    "how", "can", "do", "does", "tell", "me",
    "about", "available", "provide", "provides",
    "farmers", "farmer", "schemes", "scheme",
    "paddy", "rice", "agricultural", "agriculture",
    "tamil", "nadu", "kerala", "central", "government"
}

TOPIC_TERMS = {
    "insurance": [
        "insurance", "insured", "premium", "crop failure"
    ],
    "seed": [
        "seed", "seeds", "distribution",
        "production", "certified"
    ],
    "mechanization": [
        "mechanisation", "mechanization",
        "machinery", "implement", "pumpset",
        "tractor", "tiller", "rotavator",
        "harvester", "transplanter"
    ],
    "general": []
}


def extract_keywords(question):
    words = re.findall(r"[a-zA-Z]+", question.lower())

    return list(dict.fromkeys(
        word for word in words
        if word not in STOPWORDS and len(word) > 2
    ))


def detect_region(question):
    question = question.lower()

    if "tamil nadu" in question:
        return "Tamil Nadu"

    if "kerala" in question:
        return "Kerala"

    return None


def detect_topic(question):
    question = question.lower()

    if any(x in question for x in ["insurance", "insured"]):
        return "insurance"

    if any(x in question for x in ["seed", "seeds", "distribution"]):
        return "seed"

    if any(x in question for x in [
        "mechanization", "mechanisation",
        "machinery", "implements", "pumpset",
        "tractor", "tiller"
    ]):
        return "mechanization"

    return "general"


def graph_search(question):

    keywords = extract_keywords(question)
    region = detect_region(question)
    topic = detect_topic(question)
    topic_terms = TOPIC_TERMS[topic]

    query = """
    MATCH (g:Government)-[:INTRODUCED]->(s:Scheme)
    MATCH (s)-[:AVAILABLE_IN]->(r:Region)

    OPTIONAL MATCH (s)-[:BELONGS_TO]->(c:Category)

    WITH g, s, r, c,

    reduce(score = 0, keyword IN $keywords |
        score +
        CASE
            WHEN toLower(coalesce(s.name, ''))
                 CONTAINS keyword THEN 5
            WHEN toLower(coalesce(s.description, ''))
                 CONTAINS keyword THEN 1
            ELSE 0
        END
    ) AS relevance,

    reduce(score = 0, term IN $topic_terms |
        score +
        CASE
            WHEN toLower(coalesce(s.name, ''))
                 CONTAINS term THEN 5
            WHEN toLower(coalesce(s.description, ''))
                 CONTAINS term THEN 1
            ELSE 0
        END
    ) AS topic_score

    WHERE
        ($region IS NULL OR
         r.name = $region OR
         g.name = 'Central Government')

    AND (
        $topic = 'general'
        OR topic_score > 0
    )

    RETURN
        s.name AS scheme,
        s.description AS description,
        s.source AS source,
        g.name AS government,
        r.name AS region,
        c.name AS category,
        relevance,
        topic_score

    ORDER BY topic_score DESC, relevance DESC
    LIMIT 10
    """

    with get_neo4j_driver() as driver:
        with driver.session(database=DATABASE) as session:
            records = session.run(
                query,
                keywords=keywords,
                region=region,
                topic=topic,
                topic_terms=topic_terms
            )

            return [record.data() for record in records]


def graph_rag(question):

    results = graph_search(question)

    if not results:
        return "No relevant schemes found in the knowledge graph."

    context = "\n\n".join(
        f"""
Scheme: {record['scheme']}
Region: {record['region']}
Government: {record['government']}
Description: {record['description']}
Source: {record['source']}
"""
        for record in results
    )

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    prompt = f"""
You are a TNAU agricultural information assistant.

Answer only from the retrieved records.

Rules:
- Include relevant scheme names.
- Mention region and government.
- Explain benefits only when explicitly present.
- Mention source documents.
- Do not invent information.
- Do not assume historical schemes are currently active.
- Do not introduce schemes absent from the retrieved records.

Retrieved Records:
{context}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)
    return response.content


if __name__ == "__main__":

    question = input("Ask about TNAU schemes: ")

    print("\nKeywords:", extract_keywords(question))
    print("Region:", detect_region(question) or "All regions")
    print("Topic:", detect_topic(question))

    results = graph_search(question)

    print("\nMatching Graph Records:")

    for result in results:
        print(
            result["scheme"],
            "| Region:", result["region"],
            "| Topic Score:", result["topic_score"],
            "| Relevance:", result["relevance"]
        )

    print("\nGraph RAG Answer:\n")
    print(graph_rag(question))
