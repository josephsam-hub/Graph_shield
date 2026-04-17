# app/api/alerts.py — Karthika
from fastapi import APIRouter
from app.graph.neo4j_client import neo4j
from app.detectors.scorer import run_all_detectors
from app.api.ingest import get_cached_risk_score, cache_risk_score
import asyncio

router = APIRouter()

@router.get("/")
async def get_alerts(min_score: float = 70.0, limit: int = 50):
    results = neo4j.run("""
        MATCH (a:Account)
        WHERE a.risk_score >= $min_score
        RETURN a.id as id, a.risk_score as score,
               a.alert_level as level, a.last_seen as last_seen
        ORDER BY a.risk_score DESC LIMIT $limit
    """, min_score=min_score, limit=limit, timeout=3)
    
    alerts = []
    for r in results:
        alert_data = dict(r)
        
        # Try to get cached full risk score with AI summary
        cached_score = await get_cached_risk_score(alert_data["id"])
        if cached_score:
            alert_data.update(cached_score)
        
        alerts.append(alert_data)
    
    return alerts

@router.get("/{account_id}/rescore")
async def rescore(account_id: str):
    try:
        risk_score = run_all_detectors(account_id)
        
        # Cache the new score
        await cache_risk_score(account_id, risk_score.dict())
        
        return risk_score.dict()
    except Exception as e:
        return {"error": f"Failed to rescore: {str(e)}"}

@router.get("/{account_id}")
async def get_account_alert(account_id: str):
    """Get detailed alert for a specific account"""
    # Check cache first
    cached_score = await get_cached_risk_score(account_id)
    if cached_score:
        return cached_score
    
    # Generate fresh score
    try:
        risk_score = run_all_detectors(account_id)
        await cache_risk_score(account_id, risk_score.dict())
        return risk_score.dict()
    except Exception as e:
        return {"error": f"Failed to get account alert: {str(e)}"}