
import os

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")


def get_neo4j_driver():
    uri = os.getenv("NEO4J_URI")
    username = os.getenv("NEO4J_USERNAME")
    password = os.getenv("NEO4J_PASSWORD")

    if not all([uri, username, password]):
        raise ValueError("Neo4j credentials are missing in .env")

    return GraphDatabase.driver(
        uri,
        auth=(username, password)
    )


def verify_connection():
    with get_neo4j_driver() as driver:
        driver.verify_connectivity()
        print("Neo4j Aura Connected Successfully!")


def store_scheme_graph(schemes):

    query = """
    MERGE (s:Scheme {name: $name, region: $region})
    SET s.description = $description,
        s.source = $source,
        s.government = $government

    MERGE (g:Government {name: $government})
    MERGE (g)-[:INTRODUCED]->(s)

    MERGE (r:Region {name: $region})
    MERGE (s)-[:AVAILABLE_IN]->(r)

    MERGE (c:Category {name: $category})
    MERGE (s)-[:BELONGS_TO]->(c)
    """

    with get_neo4j_driver() as driver:
        with driver.session(database=DATABASE) as session:

            for scheme in schemes:
                session.run(query, **scheme)

    print(f"Stored {len(schemes)} schemes in Neo4j.")


if __name__ == "__main__":
    verify_connection()
