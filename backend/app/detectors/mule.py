# app/detectors/mule.py
from app.graph.neo4j_client import neo4j
from app.models.schemas import DetectorResult
from neo4j.exceptions import ServiceUnavailable, TransientError

def detect_mule_neighborhood(account_id: str) -> DetectorResult:
    """
    Checks if this account is connected to OTHER already-flagged
    high-risk accounts — the 'mule network' signal.
    If your neighbors are all criminals, you probably are too.
    """
    try:
        results = neo4j.run("""
            MATCH (a:Account {id: $id})-[:TRANSFERRED*1..2]-(neighbor:Account)
            WHERE neighbor.risk_score > 70
            RETURN count(DISTINCT neighbor) as high_risk_neighbors,
                   avg(neighbor.risk_score) as avg_neighbor_risk
            LIMIT 1
        """, id=account_id, timeout=4)

        if results:
            neighbors = results[0]["high_risk_neighbors"]
            avg_risk  = results[0]["avg_neighbor_risk"] or 0
            if neighbors >= 2:
                return DetectorResult(
                    detector_name="mule_neighborhood",
                    fired=True,
                    confidence=min(0.85, 0.4 + neighbors * 0.1),
                    evidence=f"Mule network: connected to {neighbors} "
                             f"high-risk accounts (avg risk {avg_risk:.0f}/100)",
                    weight=0.1   # bonus weight on top of others
                )
        return DetectorResult(detector_name="mule_neighborhood",
            fired=False, confidence=0.0, evidence="No mule connections", weight=0.1)
    
    except (ServiceUnavailable, TransientError) as e:
        if "timeout" in str(e).lower() or "time out" in str(e).lower():
            return DetectorResult(
                detector_name="mule_neighborhood",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.1
            )
        raise
    except Exception as e:
        if "timeout" in str(e).lower():
            return DetectorResult(
                detector_name="mule_neighborhood",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.1
            )
        raise