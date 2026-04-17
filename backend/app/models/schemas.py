# app/models/schemas.py
from pydantic import BaseModel
from typing import List, Optional

class Transaction(BaseModel):
    txn_id: str
    from_account: str
    to_account: str
    amount: float
    timestamp: str        # ISO format
    channel: str          # UPI / NEFT / RTGS / ATM

class DetectorResult(BaseModel):
    detector_name: str
    fired: bool           # True = fraud pattern found
    confidence: float     # 0.0 to 1.0
    evidence: str         # plain English reason
    weight: float         # 0.4, 0.3, 0.15, 0.15

class RiskScore(BaseModel):
    account_id: str
    score: float          # 0–100
    alert_level: str      # HIGH / MEDIUM / LOW / CLEAR
    reasons: List[str]    # list of plain English reasons
    detectors_fired: List[DetectorResult]
    timestamp: str
    ai_summary: Optional[str] = None  # Claude-generated explanation

class GraphNode(BaseModel):
    id: str
    risk: float
    status: str           # active / dormant
    name: str

class GraphEdge(BaseModel):
    source: str
    target: str
    amount: float
    timestamp: str

class GraphResponse(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]