# app/graph/neo4j_client.py
from neo4j import GraphDatabase
import os

class Neo4jClient:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            auth=("neo4j", os.getenv("NEO4J_PASSWORD", "graphshield2026"))
        )

    def run(self, query, timeout: int = 5, **params):
        with self.driver.session() as session:
            result = session.run(query, parameters=params)
            return list(result)

    def setup_schema(self):
        """Run once on startup to create indexes"""
        queries = [
            "CREATE CONSTRAINT IF NOT EXISTS FOR (a:Account) REQUIRE a.id IS UNIQUE",
            "CREATE INDEX IF NOT EXISTS FOR (a:Account) ON (a.risk_score)",
            "CREATE INDEX IF NOT EXISTS FOR (a:Account) ON (a.status)",
        ]
        for q in queries:
            self.run(q)

neo4j = Neo4jClient()