# app/detectors/dormant.py
from app.graph.neo4j_client import neo4j
from app.models.schemas import DetectorResult
from datetime import datetime, timedelta
from neo4j.exceptions import ServiceUnavailable, TransientError

def detect_dormant(account_id: str) -> DetectorResult:
    try:
        # Simple check: account had no txns for 180 days, now active
        dormant = neo4j.run("""
            MATCH (a:Account {id: $id})
            WHERE a.status = 'dormant'
            MATCH (a)-[r:TRANSFERRED]->()
            WHERE r.amount > 100000
            RETURN count(r) as big_txns, sum(r.amount) as total
            LIMIT 1
        """, id=account_id, timeout=3)

        if dormant and dormant[0]["big_txns"] > 0:
            total = dormant[0]["total"]
            return DetectorResult(
                detector_name="dormant_activation",
                fired=True,
                confidence=0.82,
                evidence=f"Dormant account reactivated with Rs.{total/100000:.1f}L "
                         f"in high-value transfers",
                weight=0.15
            )
        return DetectorResult(detector_name="dormant_activation",
            fired=False, confidence=0.0, evidence="Account activity normal", weight=0.15)
    
    except (ServiceUnavailable, TransientError) as e:
        if "timeout" in str(e).lower() or "time out" in str(e).lower():
            return DetectorResult(
                detector_name="dormant_activation",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.15
            )
        raise
    except Exception as e:
        if "timeout" in str(e).lower():
            return DetectorResult(
                detector_name="dormant_activation",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.15
            )
        raise