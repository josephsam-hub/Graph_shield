# data/demo_setup.py
# Pre-loads 5 deterministic fraud scenarios into Neo4j for the hackathon demo.
# Run: python -m data.demo_setup  (from backend/)
# After this, ACC0001 scores ~94, ACC0005 scores ~76, etc.

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.graph.neo4j_client import neo4j
from datetime import datetime, timedelta


def ts(hours_ago: int = 0, minutes_ago: int = 0) -> str:
    return (datetime.now() - timedelta(hours=hours_ago, minutes=minutes_ago)).strftime('%Y-%m-%d %H:%M:%S')


def create_account(account_id: str, status: str = 'active', risk_score: float = 0.0, name: str = None):
    neo4j.run("""
        MERGE (a:Account {id: $id})
        SET a.status = $status, a.risk_score = $risk_score,
            a.name = $name, a.last_seen = $last_seen, a.alert_level = $level
    """,
    id=account_id, status=status, risk_score=risk_score,
    name=name or account_id, last_seen=ts(),
    level='HIGH' if risk_score > 70 else 'MEDIUM' if risk_score > 40 else 'LOW')


def create_transfer(from_id: str, to_id: str, txn_id: str, amount: float, channel: str, hours_ago: int = 0, minutes_ago: int = 0):
    neo4j.run("""
        MATCH (a:Account {id: $from_id}), (b:Account {id: $to_id})
        CREATE (a)-[r:TRANSFERRED {
            txn_id: $txn_id, amount: $amount,
            channel: $channel, timestamp: $ts
        }]->(b)
    """,
    from_id=from_id, to_id=to_id, txn_id=txn_id,
    amount=amount, channel=channel, ts=ts(hours_ago, minutes_ago))


def setup_scenario_1_cycle():
    """ACC0001 → ACC0002 → ACC0003 → ACC0004 → ACC0001 (round-trip Rs.47L in 72hrs)"""
    print("Setting up Scenario 1: Cycle Laundering (ACC0001)...")
    for acc_id in ['ACC0001', 'ACC0002', 'ACC0003', 'ACC0004']:
        create_account(acc_id, 'active', 0.0)

    transfers = [
        ('ACC0001', 'ACC0002', 'TXN_C001', 4700000, 'NEFT', 70),
        ('ACC0002', 'ACC0003', 'TXN_C002', 4600000, 'NEFT', 60),
        ('ACC0003', 'ACC0004', 'TXN_C003', 4500000, 'NEFT', 50),
        ('ACC0004', 'ACC0001', 'TXN_C004', 4400000, 'NEFT', 40),
        # Second cycle to strengthen signal
        ('ACC0001', 'ACC0002', 'TXN_C005', 2300000, 'RTGS', 20),
        ('ACC0002', 'ACC0003', 'TXN_C006', 2200000, 'RTGS', 15),
        ('ACC0003', 'ACC0001', 'TXN_C007', 2100000, 'RTGS', 10),
    ]
    for t in transfers:
        create_transfer(*t)
    print("  Scenario 1 done — ACC0001 should score HIGH ~94")


def setup_scenario_2_structuring():
    """ACC0005: 24 transfers just under Rs.50K in 24hrs (structuring)"""
    print("Setting up Scenario 2: Structuring (ACC0005)...")
    create_account('ACC0005', 'active', 0.0)
    for i in range(24):
        target = f"ACC{100 + i:04d}"
        create_account(target, 'active', 0.0)
        create_transfer('ACC0005', target, f'TXN_S{i:03d}', 47000 + (i * 100), 'UPI', hours_ago=0, minutes_ago=(i * 55))
    print("  Scenario 2 done — ACC0005 should score HIGH ~76")


def setup_scenario_3_layering():
    """ACC0008: sends to 8 unique accounts within 60 minutes (rapid layering)"""
    print("Setting up Scenario 3: Rapid Layering (ACC0008)...")
    create_account('ACC0008', 'active', 0.0)
    targets = ['ACC0009', 'ACC0010', 'ACC0011', 'ACC0012', 'ACC0200', 'ACC0201', 'ACC0202', 'ACC0203']
    for i, target in enumerate(targets):
        create_account(target, 'active', 0.0)
        create_transfer('ACC0008', target, f'TXN_L{i:03d}', 500000 + (i * 50000), 'RTGS', hours_ago=0, minutes_ago=(i * 7))
    print("  Scenario 3 done — ACC0008 should score MEDIUM/HIGH")


def setup_scenario_4_dormant():
    """ACC0013: dormant account suddenly transfers Rs.12L"""
    print("Setting up Scenario 4: Dormant Activation (ACC0013)...")
    create_account('ACC0013', 'dormant', 0.0, 'Dormant Shell Co')
    create_account('ACC0250', 'active', 0.0)
    create_account('ACC0251', 'active', 0.0)
    create_transfer('ACC0013', 'ACC0250', 'TXN_D001', 700000, 'NEFT', hours_ago=5)
    create_transfer('ACC0013', 'ACC0251', 'TXN_D002', 500000, 'NEFT', hours_ago=4)
    print("  Scenario 4 done — ACC0013 should score MEDIUM")


def setup_scenario_5_mule():
    """ACC0016: connected to 3 already-flagged high-risk accounts"""
    print("Setting up Scenario 5: Mule Network (ACC0016)...")
    # Pre-flag the neighbors as high risk
    create_account('ACC0017', 'active', 85.0)
    create_account('ACC0018', 'active', 78.0)
    create_account('ACC0019', 'active', 91.0)
    create_account('ACC0016', 'active', 0.0)

    create_transfer('ACC0016', 'ACC0017', 'TXN_M001', 150000, 'UPI', hours_ago=3)
    create_transfer('ACC0016', 'ACC0018', 'TXN_M002', 200000, 'UPI', hours_ago=2)
    create_transfer('ACC0019', 'ACC0016', 'TXN_M003', 180000, 'UPI', hours_ago=1)
    print("  Scenario 5 done — ACC0016 should score MEDIUM (mule neighborhood)")


def clear_demo_data():
    print("Clearing existing demo data...")
    neo4j.run("MATCH (n) DETACH DELETE n")
    print("  Cleared.")


def run_demo_setup():
    print("\n" + "="*60)
    print("GRAPHSHIELD DEMO SETUP")
    print("="*60)

    clear_demo_data()
    neo4j.setup_schema()

    setup_scenario_1_cycle()
    setup_scenario_2_structuring()
    setup_scenario_3_layering()
    setup_scenario_4_dormant()
    setup_scenario_5_mule()

    # Verify
    counts = neo4j.run("MATCH (a:Account) RETURN count(a) as accounts")
    txn_counts = neo4j.run("MATCH ()-[r:TRANSFERRED]->() RETURN count(r) as txns")
    print("\n" + "="*60)
    print(f"Demo setup complete!")
    print(f"  Accounts: {counts[0]['accounts']}")
    print(f"  Transactions: {txn_counts[0]['txns']}")
    print("\nExpected scores after running detectors:")
    print("  ACC0001 → HIGH  ~94  (cycle laundering)")
    print("  ACC0005 → HIGH  ~76  (structuring)")
    print("  ACC0008 → HIGH  ~72  (rapid layering)")
    print("  ACC0013 → MEDIUM ~55 (dormant activation)")
    print("  ACC0016 → MEDIUM ~48 (mule neighborhood)")
    print("="*60)


if __name__ == "__main__":
    run_demo_setup()
