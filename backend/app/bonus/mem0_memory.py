# app/bonus/mem0_memory.py - Persistent Agent Memory
import os
from mem0 import Memory
from typing import List, Dict, Optional
from datetime import datetime

class FraudMemory:
    def __init__(self):
        self.memory = Memory()
        self.user_id = "graphshield-agent"
    
    def add_fraud_case(self, account_id: str, patterns: List[str], score: float, explanation: str):
        """Store fraud case in agent memory for learning"""
        try:
            memory_entry = f"""
Fraud Case Analysis - {datetime.now().isoformat()}
Account: {account_id}
Risk Score: {score}/100
Patterns Detected: {', '.join(patterns)}
AI Analysis: {explanation}
This case will inform future similar pattern detection.
            """
            
            self.memory.add(
                memory_entry,
                user_id=self.user_id,
                metadata={
                    "account_id": account_id,
                    "risk_score": score,
                    "patterns": patterns,
                    "timestamp": datetime.now().isoformat()
                }
            )
        except Exception as e:
            print(f"Memory storage failed: {e}")
    
    def search_similar_cases(self, primary_pattern: str, limit: int = 3) -> List[Dict]:
        """Search memory for similar historical fraud cases"""
        try:
            results = self.memory.search(
                query=f"fraud patterns similar to {primary_pattern}",
                user_id=self.user_id,
                limit=limit
            )
            
            similar_cases = []
            for result in results:
                metadata = result.get("metadata", {})
                similar_cases.append({
                    "account_id": metadata.get("account_id", "Unknown"),
                    "risk_score": metadata.get("risk_score", 0),
                    "patterns": metadata.get("patterns", []),
                    "timestamp": metadata.get("timestamp", ""),
                    "similarity_score": result.get("score", 0)
                })
            
            return similar_cases
        except Exception as e:
            print(f"Memory search failed: {e}")
            return []
    
    def get_pattern_statistics(self) -> Dict:
        """Get statistics on fraud patterns from memory"""
        try:
            all_memories = self.memory.get_all(user_id=self.user_id)
            
            pattern_counts = {}
            total_cases = len(all_memories)
            
            for memory_entry in all_memories:
                patterns = memory_entry.get("metadata", {}).get("patterns", [])
                for pattern in patterns:
                    pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
            
            # Calculate percentages
            pattern_stats = {}
            for pattern, count in pattern_counts.items():
                pattern_stats[pattern] = {
                    "count": count,
                    "percentage": round((count / total_cases) * 100, 1) if total_cases > 0 else 0
                }
            
            return {
                "total_cases": total_cases,
                "pattern_distribution": pattern_stats,
                "most_common": max(pattern_counts.items(), key=lambda x: x[1])[0] if pattern_counts else None
            }
        except Exception as e:
            print(f"Pattern statistics failed: {e}")
            return {}

# Singleton instance for global access
fraud_memory = FraudMemory()

def learn_from_case(account_id: str, detectors_fired: List[Dict], score: float, ai_explanation: str):
    """Learn from new fraud case for future improvement"""
    patterns = [detector.get("detector_name", "") for detector in detectors_fired]
    fraud_memory.add_fraud_case(account_id, patterns, score, ai_explanation)

def get_historical_context(primary_pattern: str) -> List[Dict]:
    """Get historical context for pattern matching"""
    return fraud_memory.search_similar_cases(primary_pattern)

def get_pattern_insights() -> Dict:
    """Get insights from pattern history"""
    return fraud_memory.get_pattern_statistics()
