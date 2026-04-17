# app/graph/loader.py
from app.graph.neo4j_client import neo4j
from app.models.schemas import Transaction

def upsert_transaction(txn: Transaction):
    """Called every time a transaction comes in via Kafka"""
    neo4j.run("""
        MERGE (a:Account {id: $from_id})
        ON CREATE SET a.status = 'active', a.risk_score = 0,
                      a.first_seen = $ts, a.last_seen = $ts
        ON MATCH SET  a.last_seen = $ts

        MERGE (b:Account {id: $to_id})
        ON CREATE SET b.status = 'active', b.risk_score = 0,
                      b.first_seen = $ts, b.last_seen = $ts
        ON MATCH SET  b.last_seen = $ts

        CREATE (a)-[:TRANSFERRED {
            txn_id: $txn_id,
            amount: $amount,
            timestamp: $ts,
            channel: $channel
        }]->(b)
    """,
        from_id=txn.from_account,
        to_id=txn.to_account,
        txn_id=txn.txn_id,
        amount=txn.amount,
        ts=txn.timestamp,
        channel=txn.channel
    )