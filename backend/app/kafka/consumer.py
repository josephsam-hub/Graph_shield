# app/kafka/consumer.py
from kafka import KafkaConsumer
from app.graph.loader import upsert_transaction
from app.models.schemas import Transaction, RiskScore
from app.detectors.scorer import run_all_detectors
from app.graph.neo4j_client import neo4j
import json, threading, os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def store_alert(score: RiskScore):
    """Store high-risk alert in Neo4j for dashboard display"""
    try:
        neo4j.run("""
            CREATE (a:Alert {
                id: $account_id,
                score: $score,
                level: $level,
                reasons: $reasons,
                timestamp: $timestamp,
                ai_summary: $ai_summary
            })
        """, 
            account_id=score.account_id,
            score=score.score,
            level=score.alert_level,
            reasons=score.reasons,
            timestamp=score.timestamp,
            ai_summary=score.ai_summary or "No AI summary available"
        )
        logger.info(f"Stored alert for account {score.account_id} with score {score.score}")
    except Exception as e:
        logger.error(f"Failed to store alert: {e}")

def start_consumer():
    """Start Kafka consumer for real-time transaction processing"""
    try:
        consumer = KafkaConsumer(
            'txn.raw',
            bootstrap_servers=os.getenv('KAFKA_HOST', 'localhost:9092'),
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            group_id='graphshield-group',
            auto_offset_reset='latest'
        )
        logger.info("Kafka consumer started successfully")
        
        for msg in consumer:
            try:
                txn = Transaction(**msg.value)
                upsert_transaction(txn)           # Step 2 
                score = run_all_detectors(txn.from_account)  # Step 3 
                if score.score > 70:
                    store_alert(score)            # Step 4 
            except Exception as e:
                logger.error(f"Error processing message: {e}")
                continue
                
    except Exception as e:
        logger.error(f"Kafka consumer error: {e}")
        # Fallback to REST processing for hackathon demo
        logger.info("Kafka not available - use REST /ingest endpoint instead")

# For hackathon without Kafka — use REST fallback
# POST /ingest accepts the same Transaction model
def start_consumer_thread():
    """Run consumer in background thread"""
    thread = threading.Thread(target=start_consumer, daemon=True)
    thread.start()
    return thread