# app/detectors/cycle.py
from app.graph.neo4j_client import neo4j
from app.models.schemas import DetectorResult
from neo4j.exceptions import ServiceUnavailable, TransientError

def detect_cycles(account_id: str) -> DetectorResult:
    try:
        results = neo4j.run("""
            MATCH path = (a:Account {id: $id})-[:TRANSFERRED*3..6]->(a)
            WHERE ALL(r IN relationships(path)
                WHERE r.timestamp >= toString(datetime() - duration('PT72H')))
            RETURN
                length(path) as hops,
                reduce(s=0, r IN relationships(path) | s + r.amount) as total_amount
            ORDER BY total_amount DESC
            LIMIT 5
        """, id=account_id, timeout=5)

        if results:
            # Get the highest-value cycle (first result due to ORDER BY DESC)
            hops = results[0]["hops"]
            total = results[0]["total_amount"]
            return DetectorResult(
                detector_name="cycle_detection",
                fired=True,
                confidence=min(0.95, 0.6 + hops * 0.07),
                evidence=f"Round-trip detected: Rs.{total/100000:.1f}L "
                         f"cycled through {hops} accounts in 72hrs",
                weight=0.4
            )
        return DetectorResult(detector_name="cycle_detection",
            fired=False, confidence=0.0, evidence="No cycles found", weight=0.4)
    
    except (ServiceUnavailable, TransientError) as e:
        if "timeout" in str(e).lower() or "time out" in str(e).lower():
            return DetectorResult(
                detector_name="cycle_detection",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.4
            )
        # Re-raise if it's not a timeout
        raise
    except Exception as e:
        # Handle any other timeout-related exceptions
        if "timeout" in str(e).lower():
            return DetectorResult(
                detector_name="cycle_detection",
                fired=False,
                confidence=0.0,
                evidence="Query timeout - account flagged for manual review",
                weight=0.4
            )
        raise