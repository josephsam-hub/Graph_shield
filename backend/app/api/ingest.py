# app/api/ingest.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.detectors.scorer import run_all_detectors
from app.graph.neo4j_client import neo4j
import httpx
import os
from typing import Optional

router = APIRouter()

class TransactionRequest(BaseModel):
    txn_id: str
    from_account: str
    to_account: str
    amount: float
    timestamp: str
    channel: str

def get_redis_client():
    """Get Upstash Redis client using REST API"""
    redis_url = os.getenv("UPSTASH_REDIS_REST_URL")
    redis_token = os.getenv("UPSTASH_REDIS_REST_TOKEN")
    
    if not redis_url or not redis_token:
        return None
    
    return {
        "url": redis_url,
        "headers": {"Authorization": f"Bearer {redis_token}"}
    }

async def get_cached_risk_score(account_id: str) -> Optional[dict]:
    """Get risk score from Redis cache"""
    redis_config = get_redis_client()
    if not redis_config:
        return None
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{redis_config['url']}/get/risk:{account_id}",
                headers=redis_config['headers']
            )
            if response.status_code == 200:
                data = response.json()
                if data.get("result"):
                    import json
                    return json.loads(data["result"])
    except Exception:
        pass
    
    return None

async def cache_risk_score(account_id: str, risk_score: dict):
    """Cache risk score in Redis with 5-minute TTL"""
    redis_config = get_redis_client()
    if not redis_config:
        return
    
    try:
        import json
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{redis_config['url']}/set/risk:{account_id}",
                headers=redis_config['headers'],
                json={
                    "value": json.dumps(risk_score),
                    "ex": 300  # 5 minutes TTL
                }
            )
    except Exception:
        pass

@router.post("/")
async def ingest_transaction(txn: TransactionRequest):
    """Ingest a single transaction and return updated risk score"""
    
    # Insert transaction into Neo4j
    try:
        neo4j.run("""
            MERGE (a:Account {id: $from_id})
            SET a.status = 'active', a.last_seen = datetime()
            MERGE (b:Account {id: $to_id})
            SET b.status = 'active', b.last_seen = datetime()
            CREATE (a)-[r:TRANSFERRED {
                txn_id: $txn_id,
                amount: $amount,
                timestamp: $timestamp,
                channel: $channel
            }]->(b)
        """, 
        from_id=txn.from_account,
        to_id=txn.to_account,
        txn_id=txn.txn_id,
        amount=txn.amount,
        timestamp=txn.timestamp,
        channel=txn.channel,
        timeout=3
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to store transaction: {str(e)}")
    
    # Check cache first for from_account
    cached_score = await get_cached_risk_score(txn.from_account)
    
    if cached_score:
        # Return cached score
        return cached_score
    
    # Run detectors and compute new score
    try:
        risk_score = run_all_detectors(txn.from_account)
        
        # Cache the result
        await cache_risk_score(txn.from_account, risk_score.dict())
        
        return risk_score.dict()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compute risk score: {str(e)}")

@router.post("/batch")
async def ingest_batch_transactions(transactions: list[TransactionRequest]):
    """Ingest multiple transactions in batch"""
    results = []
    for txn in transactions:
        try:
            result = await ingest_transaction(txn)
            results.append({"txn_id": txn.txn_id, "status": "success", "risk_score": result})
        except Exception as e:
            results.append({"txn_id": txn.txn_id, "status": "error", "error": str(e)})
    return {"results": results}


@router.post("/agent")
async def ingest_with_agent(txn: TransactionRequest):
    """Ingest a transaction and run the full LangGraph agent pipeline."""
    # Store transaction first
    try:
        neo4j.run("""
            MERGE (a:Account {id: $from_id})
            SET a.status = 'active', a.last_seen = datetime()
            MERGE (b:Account {id: $to_id})
            SET b.status = 'active', b.last_seen = datetime()
            CREATE (a)-[r:TRANSFERRED {
                txn_id: $txn_id, amount: $amount,
                timestamp: $timestamp, channel: $channel
            }]->(b)
        """,
        from_id=txn.from_account, to_id=txn.to_account,
        txn_id=txn.txn_id, amount=txn.amount,
        timestamp=txn.timestamp, channel=txn.channel, timeout=3)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to store transaction: {str(e)}")

    # Check cache
    cached = await get_cached_risk_score(txn.from_account)
    if cached:
        return cached

    # Run LangGraph agent
    try:
        from app.agent.fraud_graph import run_agent_detection
        result = await run_agent_detection(txn.from_account)
        await cache_risk_score(txn.from_account, result)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent detection failed: {str(e)}")