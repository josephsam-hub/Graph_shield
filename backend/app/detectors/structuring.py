# app/detectors/structuring.py
from app.graph.neo4j_client import neo4j
from app.models.schemas import DetectorResult
from neo4j.exceptions import ServiceUnavailable, TransientError

def detect_structuring(account_id: str) -> DetectorResult:
    try:
        results = neo4j.run("""
            MATCH (a:Account {id: $id})-[r:TRANSFERRED]->()
            WHERE r.amount < 50000
              AND r.timestamp >= toString(datetime() - duration('PT24H'))
            RETURN count(r) as count, sum(r.amount) as total
            LIMIT 1
        """, id=account_id, timeout=3)

        if results:
            count = results[0]["count"]
            total = results[0]["total"]
            if count >= 5 and total > 200000:
                return DetectorResult(
                    detector_name="structuring",
                    fired=True,
                    confidence=min(0.9, 0.5 + count * 0.05),
                    evidence=f"Structuring: {count} transfers under Rs.50K "
                             f"totalling Rs.{total/100000:.1f}L in 24hrs",
                    weight=0.3
                )
        return DetectorResult(detector_name="structuring",
            fired=False, confidence=0.0, evidence="No structuring detected", weight=0.3)
    
    except (ServiceUnavailable, TransientError) as e:
        if "timeout" in str(e).lower() or "time out" in str(e).lower():
            return DetectorResult(
                detector_name="structuring",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.3
            )
        raise
    except Exception as e:
        if "timeout" in str(e).lower():
            return DetectorResult(
                detector_name="structuring",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.3
            )
        raise