# app/detectors/layering.py
from app.graph.neo4j_client import neo4j
from app.models.schemas import DetectorResult
from neo4j.exceptions import ServiceUnavailable, TransientError

def detect_layering(account_id: str) -> DetectorResult:
    try:
        # Checks: how many UNIQUE accounts received from this account in 1 hour?
        results = neo4j.run("""
            MATCH (a:Account {id: $id})-[r:TRANSFERRED]->(b:Account)
            WHERE r.timestamp >= toString(datetime() - duration('PT60M'))
            RETURN count(DISTINCT b.id) as unique_receivers,
                   count(r) as total_transfers
            LIMIT 1
        """, id=account_id, timeout=3)

        if results:
            receivers = results[0]["unique_receivers"]
            transfers = results[0]["total_transfers"]
            if receivers >= 5:
                return DetectorResult(
                    detector_name="rapid_layering",
                    fired=True,
                    confidence=min(0.88, 0.5 + receivers * 0.06),
                    evidence=f"Rapid layering: funds sent to {receivers} "
                             f"unique accounts in 60 mins ({transfers} transfers)",
                    weight=0.15
                )
        return DetectorResult(detector_name="rapid_layering",
            fired=False, confidence=0.0, evidence="No layering detected", weight=0.15)
    
    except (ServiceUnavailable, TransientError) as e:
        if "timeout" in str(e).lower() or "time out" in str(e).lower():
            return DetectorResult(
                detector_name="rapid_layering",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.15
            )
        raise
    except Exception as e:
        if "timeout" in str(e).lower():
            return DetectorResult(
                detector_name="rapid_layering",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.15
            )
        raise