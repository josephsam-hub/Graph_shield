# app/api/graph.py — Karthika
from fastapi import APIRouter
from app.graph.neo4j_client import neo4j

router = APIRouter()

@router.get("/{account_id}")
def get_subgraph(account_id: str, hops: int = 3):
    """Returns Cytoscape.js-ready nodes + edges"""
    results = neo4j.run("""
        MATCH path = (a:Account {id: $id})-[:TRANSFERRED*1..$hops]-(b:Account)
        UNWIND nodes(path) as n
        UNWIND relationships(path) as r
        RETURN DISTINCT
            n.id as node_id, n.risk_score as risk, n.status as status,
            startNode(r).id as src, endNode(r).id as tgt,
            r.amount as amount, r.timestamp as ts
        ORDER BY r.timestamp DESC
    """, id=account_id, hops=hops, timeout=5)

    nodes = {}; edges = []
    node_amounts = {}
    
    for row in results:
        node_id = row["node_id"]
        risk = row["risk"] or 0
        
        # Calculate label based on risk
        if risk > 70:
            label = "HIGH"
        elif risk >= 40:
            label = "MEDIUM"
        else:
            label = "LOW"
        
        # Initialize node if not exists
        if node_id not in nodes:
            nodes[node_id] = {
                "data": {
                    "id": node_id,
                    "risk": risk,
                    "status": row["status"],
                    "label": label,
                    "total_amount": 0
                }
            }
            node_amounts[node_id] = 0
        
        # Add edge
        edges.append({"data": {
            "source": row["src"], 
            "target": row["tgt"],
            "amount": row["amount"], 
            "timestamp": row["ts"]
        }})
        
        # Update total amount for source node (outgoing transfers)
        if row["src"] == node_id:
            node_amounts[node_id] += row["amount"]
            nodes[node_id]["data"]["total_amount"] = node_amounts[node_id]
    
    return {"nodes": list(nodes.values()), "edges": edges}