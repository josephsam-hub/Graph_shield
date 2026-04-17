# app/detectors/scorer.py
from app.detectors.cycle       import detect_cycles
from app.detectors.structuring import detect_structuring
from app.detectors.layering    import detect_layering
from app.detectors.dormant     import detect_dormant
from app.detectors.mule        import detect_mule_neighborhood
from app.graph.neo4j_client    import neo4j
from app.models.schemas        import RiskScore
from app.ai.explainer          import generate_explanation
from concurrent.futures        import ThreadPoolExecutor, as_completed
from datetime import datetime

def run_all_detectors(account_id: str) -> RiskScore:
    detectors = [
        detect_cycles,
        detect_structuring,
        detect_layering,
        detect_dormant,
        detect_mule_neighborhood,
    ]
    results = [None] * len(detectors)
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(fn, account_id): i for i, fn in enumerate(detectors)}
        for future in as_completed(futures):
            results[futures[future]] = future.result()

    # Composite score
    score = sum(r.confidence * r.weight * 100 for r in results if r.fired)
    score = min(round(score, 1), 100.0)

    level = ("HIGH"   if score > 70 else
             "MEDIUM" if score > 40 else
             "LOW"    if score > 20 else "CLEAR")

    reasons = [r.evidence for r in results if r.fired]
    
    # Generate AI explanation for HIGH risk alerts
    ai_summary = None
    if level == "HIGH":
        try:
            # Get recent transactions for context
            txns = neo4j.run("""
                MATCH (a:Account {id: $id})-[r:TRANSFERRED]->(b:Account)
                RETURN r.amount as amount, b.id as to_account, r.timestamp as timestamp, 
                       r.channel as channel
                ORDER BY r.timestamp DESC
                LIMIT 5
            """, id=account_id, timeout=2)
            
            txns_list = [dict(txn) for txn in txns] if txns else []
            
            ai_summary = generate_explanation(
                account_id=account_id,
                score=score,
                detectors_fired=[r.dict() for r in results if r.fired],
                top_transactions=txns_list
            )
        except Exception as e:
            # Don't fail the scorer if AI explanation fails
            ai_summary = None

    # Write score back to Neo4j node
    neo4j.run("""
        MATCH (a:Account {id: $id})
        SET a.risk_score = $score, a.alert_level = $level
    """, id=account_id, score=score, level=level)

    risk_score_obj = RiskScore(
        account_id=account_id,
        score=score,
        alert_level=level,
        reasons=reasons,
        detectors_fired=[r for r in results if r.fired],
        timestamp=datetime.utcnow().isoformat(),
        ai_summary=ai_summary
    )

    # Bonus: trigger email + n8n pipeline for HIGH alerts (fire-and-forget)
    if level == "HIGH":
        try:
            import asyncio, threading
            def _fire_pipeline():
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    from app.bonus.n8n_workflow import trigger_complete_fraud_pipeline
                    loop.run_until_complete(trigger_complete_fraud_pipeline(risk_score_obj.dict()))
                except Exception:
                    pass
                finally:
                    loop.close()
            threading.Thread(target=_fire_pipeline, daemon=True).start()
        except Exception:
            pass

    return risk_score_obj