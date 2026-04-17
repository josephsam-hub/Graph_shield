# app/agent/fraud_graph.py - LangGraph Agent Orchestration
from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
from typing import TypedDict, List, Dict, Optional
import anthropic
from app.detectors.cycle import detect_cycles
from app.detectors.structuring import detect_structuring
from app.detectors.layering import detect_layering
from app.detectors.dormant import detect_dormant
from app.detectors.mule import detect_mule_neighborhood
from app.ai.explainer import generate_explanation
from app.graph.neo4j_client import neo4j
from app.models.schemas import RiskScore
from datetime import datetime

# State definition
class FraudState(TypedDict):
    account_id: str
    transactions: List[Dict]
    cycle_result: Dict
    structuring_result: Dict
    layering_result: Dict
    dormant_result: Dict
    mule_result: Dict
    risk_score: float
    alert_level: str
    ai_explanation: str
    related_accounts: List[str]
    escalate: bool
    cascade_scores: List[Dict]  # For ring member scores

def extract_ring_accounts(account_id: str) -> List[str]:
    """Extract related accounts from cycle detection"""
    try:
        results = neo4j.run("""
            MATCH path = (a:Account {id: $id})-[:TRANSFERRED*3..6]->(a)
            UNWIND nodes(path) as node
            RETURN DISTINCT node.id as account_id
            LIMIT 10
        """, id=account_id, timeout=3)
        
        if results:
            return [r["account_id"] for r in results if r["account_id"] != account_id]
        return []
    except Exception:
        return []

def run_cycle_node(state: FraudState) -> FraudState:
    """Run cycle detection and extract related accounts"""
    result = detect_cycles(state["account_id"])
    state["cycle_result"] = result.dict()

    # KEY GRAPH LOGIC: if cycle found, extract related accounts
    if result.fired:
        state["related_accounts"] = extract_ring_accounts(state["account_id"])
    else:
        state["related_accounts"] = []
    
    return state

def run_structuring_node(state: FraudState) -> FraudState:
    """Run structuring detection"""
    result = detect_structuring(state["account_id"])
    state["structuring_result"] = result.dict()
    return state

def run_layering_node(state: FraudState) -> FraudState:
    """Run layering detection"""
    result = detect_layering(state["account_id"])
    state["layering_result"] = result.dict()
    return state

def run_dormant_node(state: FraudState) -> FraudState:
    """Run dormant detection"""
    result = detect_dormant(state["account_id"])
    state["dormant_result"] = result.dict()
    return state

def run_mule_node(state: FraudState) -> FraudState:
    """Run mule detection and check for escalation"""
    result = detect_mule_neighborhood(state["account_id"])
    state["mule_result"] = result.dict()

    # If mule AND cycle both fired -> escalate immediately
    if result.fired and state["cycle_result"].get("fired"):
        state["escalate"] = True
    else:
        state["escalate"] = False
    
    return state

def run_cascade_detection(state: FraudState) -> FraudState:
    """Run detection on related accounts (ring members)"""
    cascade_scores = []
    
    for related_account in state["related_accounts"][:3]:  # Limit to prevent explosion
        try:
            # Run full detection on related account
            score = run_all_detectors_sync(related_account)
            cascade_scores.append({
                "account_id": related_account,
                "score": score.score,
                "alert_level": score.alert_level
            })
        except Exception:
            continue
    
    state["cascade_scores"] = cascade_scores
    
    # Update main account score based on ring members
    if cascade_scores:
        max_ring_score = max(s["score"] for s in cascade_scores)
        # Boost main account score if ring members are also high risk
        if max_ring_score > 70:
            state["risk_score"] = min(100, state["risk_score"] + 10)
            state["escalate"] = True
    
    return state

def run_all_detectors_sync(account_id: str) -> RiskScore:
    """Synchronous version of detector runner for cascade"""
    results = [
        detect_cycles(account_id),
        detect_structuring(account_id),
        detect_layering(account_id),
        detect_dormant(account_id),
        detect_mule_neighborhood(account_id),
    ]

    # Composite score
    score = sum(r.confidence * r.weight * 100 for r in results if r.fired)
    score = min(round(score, 1), 100.0)

    level = ("HIGH"   if score > 70 else
             "MEDIUM" if score > 40 else
             "LOW"    if score > 20 else "CLEAR")

    reasons = [r.evidence for r in results if r.fired]

    return RiskScore(
        account_id=account_id,
        score=score,
        alert_level=level,
        reasons=reasons,
        detectors_fired=[r for r in results if r.fired],
        timestamp=datetime.utcnow().isoformat()
    )

def compute_score_node(state: FraudState) -> FraudState:
    """Compute final risk score from all detectors"""
    results = [
        state["cycle_result"],
        state["structuring_result"], 
        state["layering_result"],
        state["dormant_result"],
        state["mule_result"]
    ]

    # Convert to DetectorResult objects
    detector_results = []
    for result_dict in results:
        if result_dict.get("fired"):
            detector_results.append(type('DetectorResult', (), result_dict)())

    # Composite score
    score = sum(r.confidence * r.weight * 100 for r in detector_results)
    score = min(round(score, 1), 100.0)

    level = ("HIGH"   if score > 70 else
             "MEDIUM" if score > 40 else
             "LOW"    if score > 20 else "CLEAR")

    state["risk_score"] = score
    state["alert_level"] = level
    
    return state

def decide_escalation(state: FraudState) -> str:
    """Router function - decides which path to take next"""
    if state.get("escalate"):
        return "generate_urgent_alert"
    if state.get("risk_score", 0) > 70:
        return "generate_alert"
    return END

def generate_alert_node(state: FraudState) -> FraudState:
    """Generate standard alert with AI explanation"""
    try:
        # Get recent transactions for context
        txns = neo4j.run("""
            MATCH (a:Account {id: $id})-[r:TRANSFERRED]->(b:Account)
            RETURN r.amount as amount, b.id as to_account, r.timestamp as timestamp, 
                   r.channel as channel
            ORDER BY r.timestamp DESC
            LIMIT 5
        """, id=state["account_id"], timeout=2)
        
        txns_list = [dict(txn) for txn in txns] if txns else []
        
        detectors_fired = [
            state["cycle_result"],
            state["structuring_result"],
            state["layering_result"], 
            state["dormant_result"],
            state["mule_result"]
        ]
        fired_detectors = [d for d in detectors_fired if d.get("fired")]
        
        state["ai_explanation"] = generate_explanation(
            account_id=state["account_id"],
            score=state["risk_score"],
            detectors_fired=fired_detectors,
            top_transactions=txns_list
        )
    except Exception:
        state["ai_explanation"] = f"Account {state['account_id']} shows suspicious activity with risk score {state['risk_score']}/100."
    
    return state

def generate_urgent_node(state: FraudState) -> FraudState:
    """Generate urgent alert for escalated cases"""
    # Add urgency to explanation
    base_explanation = generate_alert_node(state)["ai_explanation"]
    
    cascade_info = ""
    if state.get("cascade_scores"):
        high_risk_ring = [s for s in state["cascade_scores"] if s["score"] > 70]
        if high_risk_ring:
            cascade_info = f" CRITICAL: {len(high_risk_ring)} ring members also flagged as HIGH risk."
    
    state["ai_explanation"] = f"URGENT: {base_explanation}{cascade_info} Immediate investigation required."
    return state

def build_fraud_detection_graph():
    """Build the complete LangGraph for fraud detection"""
    graph = StateGraph(FraudState)

    # Add nodes
    graph.add_node("cycle", run_cycle_node)
    graph.add_node("structuring", run_structuring_node)
    graph.add_node("layering", run_layering_node)
    graph.add_node("dormant", run_dormant_node)
    graph.add_node("mule", run_mule_node)
    graph.add_node("cascade", run_cascade_detection)
    graph.add_node("score", compute_score_node)
    graph.add_node("generate_alert", generate_alert_node)
    graph.add_node("generate_urgent_alert", generate_urgent_node)

    # Set entry point
    graph.set_entry_point("cycle")
    
    # Flow: all detectors run, then cascade, then score, then route
    graph.add_edge("cycle", "structuring")
    graph.add_edge("structuring", "layering")
    graph.add_edge("layering", "dormant")
    graph.add_edge("dormant", "mule")
    graph.add_edge("mule", "cascade")
    graph.add_edge("cascade", "score")

    # Conditional routing after scoring
    graph.add_conditional_edges(
        "score",
        decide_escalation,
        {
            "generate_urgent_alert": "generate_urgent_alert",
            "generate_alert": "generate_alert",
            END: END,
        }
    )
    graph.add_edge("generate_alert", END)
    graph.add_edge("generate_urgent_alert", END)

    return graph.compile()

# Create the compiled graph
fraud_graph = build_fraud_detection_graph()

async def run_agent_detection(account_id: str) -> Dict:
    """Run the full agent-based fraud detection"""
    initial_state = FraudState({
        "account_id": account_id,
        "transactions": [],
        "cycle_result": {},
        "structuring_result": {},
        "layering_result": {},
        "dormant_result": {},
        "mule_result": {},
        "risk_score": 0.0,
        "alert_level": "CLEAR",
        "ai_explanation": "",
        "related_accounts": [],
        "escalate": False,
        "cascade_scores": []
    })
    
    try:
        result = fraud_graph.invoke(initial_state)
        
        # Convert to RiskScore format for compatibility
        fired_detectors = []
        for detector_key in ["cycle_result", "structuring_result", "layering_result", "dormant_result", "mule_result"]:
            detector_result = result.get(detector_key, {})
            if detector_result.get("fired"):
                fired_detectors.append(detector_result)
        
        return {
            "account_id": result["account_id"],
            "score": result["risk_score"],
            "alert_level": result["alert_level"],
            "reasons": [d.get("evidence", "") for d in fired_detectors],
            "detectors_fired": fired_detectors,
            "timestamp": datetime.utcnow().isoformat(),
            "ai_summary": result.get("ai_explanation"),
            "cascade_scores": result.get("cascade_scores", []),
            "related_accounts": result.get("related_accounts", [])
        }
    
    except Exception as e:
        # Fallback to simple detection if agent fails
        try:
            fallback_score = run_all_detectors_sync(account_id)
            return fallback_score.dict()
        except Exception:
            return {
                "account_id": account_id,
                "score": 0.0,
                "alert_level": "ERROR",
                "reasons": [f"Agent detection failed: {str(e)}"],
                "detectors_fired": [],
                "timestamp": datetime.utcnow().isoformat(),
                "ai_summary": None
            }
