import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv(override=True)


def connect():
    """Create a Neo4j database connection."""

    uri = os.getenv("NEO4J_URI")
    username = os.getenv("NEO4J_USER")
    password = os.getenv("NEO4J_PASSWORD")

    if not uri:
        raise ValueError("NEO4J_URI is missing from .env")

    if not username:
        raise ValueError("NEO4J_USER is missing from .env")

    if not password:
        raise ValueError("NEO4J_PASSWORD is missing from .env")

    driver = GraphDatabase.driver(
        uri,
        auth=(username, password),
        connection_timeout=10,
    )

    return driver


def build(records):
    """Create scheme nodes and verified crop relationships."""

    driver = connect()

    try:
        driver.verify_connectivity()

        with driver.session() as session:

            session.run(
                """
                CREATE CONSTRAINT scheme_id IF NOT EXISTS
                FOR (s:Scheme)
                REQUIRE s.id IS UNIQUE
                """
            ).consume()

            for record in records:

                session.run(
                    """
                    MERGE (s:Scheme {id: $id})
                    SET s.name = $name,
                        s.type = $type,
                        s.description = $description,
                        s.source_url = $url,
                        s.retrieved_date = $date,
                        s.status = $status
                    """,
                    id=record["id"],
                    name=record["scheme_name"],
                    type=record["scheme_type"],
                    description=record["description"],
                    url=record["source_url"],
                    date=record["retrieved_date"],
                    status=record["status"],
                ).consume()

                session.run(
                    """
                    MATCH (s:Scheme {id: $id})
                    MERGE (c:Crop {name: 'Paddy'})
                    MERGE (s)-[:APPLIES_TO_CROP]->(c)
                    """,
                    id=record["id"],
                ).consume()

        return len(records)

    finally:
        driver.close()