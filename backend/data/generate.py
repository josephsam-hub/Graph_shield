# data/generate.py - Realistic Fraud Scenario Generator
import os
import sys
import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random

try:
    from app.graph.neo4j_client import neo4j
    NEO4J_AVAILABLE = True
except ImportError:
    neo4j = None
    NEO4J_AVAILABLE = False


class FraudDataGenerator:
    def __init__(self):
        self.fake = Faker('en_IN')
        self.accounts = []
        self.transactions = []
        self.first_names = ['Rahul', 'Priya', 'Amit', 'Sneha', 'Vikram', 'Anjali', 'Rajesh', 'Kavita', 'Suresh', 'Meena']
        self.last_names = ['Kumar', 'Sharma', 'Verma', 'Gupta', 'Agarwal', 'Jain', 'Singh', 'Patel', 'Shah', 'Mishra']
        self.cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 'Pune', 'Ahmedabad']
        self.banks = ['State Bank of India', 'HDFC Bank', 'ICICI Bank', 'Axis Bank', 'PNB', 'Bank of Baroda']

    def generate_accounts(self, num_accounts: int = 501):
        print(f"Generating {num_accounts} accounts...")
        accounts = []
        for i in range(num_accounts):
            account_id = f"ACC{i:04d}"
            account_type = self._get_account_type(i)
            risk_score = self._get_base_risk(account_type, i)
            first_name = random.choice(self.first_names)
            last_name = random.choice(self.last_names)
            city = random.choice(self.cities)
            bank = random.choice(self.banks)
            days_old = random.randint(30, 1095)
            open_date = datetime.now() - timedelta(days=days_old)
            account = {
                'account_id': account_id,
                'customer_name': f"{first_name} {last_name}",
                'account_type': account_type,
                'city': city,
                'bank': bank,
                'opening_date': open_date.strftime('%Y-%m-%d'),
                'initial_balance': random.randint(10000, 500000),
                'current_balance': random.randint(5000, 10000000),
                'risk_score': risk_score,
                'status': 'active' if risk_score < 50 else 'dormant',
                'last_transaction': (datetime.now() - timedelta(hours=random.randint(1, 72))).strftime('%Y-%m-%d %H:%M:%S')
            }
            accounts.append(account)
        self.accounts = accounts
        print(f"Generated {len(accounts)} accounts")
        return accounts

    def generate_transactions(self, num_transactions: int = 10058):
        print(f"Generating {num_transactions} transactions...")
        transactions = []
        fraud_scenarios = [
            {'type': 'cycle_laundering',   'accounts': ['ACC0001', 'ACC0002', 'ACC0003', 'ACC0004'], 'pattern': self._create_cycle_pattern(),      'probability': 0.15},
            {'type': 'structuring',        'accounts': ['ACC0005', 'ACC0006', 'ACC0007'],             'pattern': self._create_structuring_pattern(), 'probability': 0.20},
            {'type': 'layering',           'accounts': ['ACC0008', 'ACC0009', 'ACC0010', 'ACC0011', 'ACC0012'], 'pattern': self._create_layering_pattern(), 'probability': 0.25},
            {'type': 'dormant_activation', 'accounts': ['ACC0013', 'ACC0014', 'ACC0015'],             'pattern': self._create_dormant_pattern(),     'probability': 0.10},
            {'type': 'mule_network',       'accounts': ['ACC0016', 'ACC0017', 'ACC0018', 'ACC0019'], 'pattern': self._create_mule_pattern(),        'probability': 0.30},
        ]
        for i in range(int(num_transactions * 0.7)):
            transactions.append(self._generate_normal_transaction(i))
        fraud_txns_count = int(num_transactions * 0.3)
        for scenario in fraud_scenarios:
            for i in range(int(fraud_txns_count * scenario['probability'])):
                transactions.append(self._generate_fraud_transaction(i, scenario))
        transactions.sort(key=lambda x: x['timestamp'])
        self.transactions = transactions
        print(f"Generated {len(transactions)} transactions ({fraud_txns_count} fraud patterns)")
        return transactions

    def _get_account_type(self, index: int) -> str:
        if index < 100:   return 'premium'
        if index < 300:   return 'business'
        if index < 450:   return 'salaried'
        return 'retail'

    def _get_base_risk(self, account_type: str, index: int) -> float:
        base = {'premium': 20.0, 'business': 35.0, 'salaried': 25.0, 'retail': 15.0}.get(account_type, 25.0)
        return base + random.uniform(-5, 10)

    def _generate_normal_transaction(self, index: int) -> dict:
        from_acc = f"ACC{random.randint(0, 500):04d}"
        to_acc   = f"ACC{random.randint(0, 500):04d}"
        min_a, max_a = random.choice([(1000, 10000), (10000, 100000), (100000, 500000), (500000, 2000000)])
        channel = random.choices(['UPI', 'NEFT', 'RTGS', 'IMPS', 'ATM'], weights=[0.6, 0.2, 0.1, 0.08, 0.02])[0]
        timestamp = (datetime.now() - timedelta(hours=random.randint(1, 72))).strftime('%Y-%m-%d %H:%M:%S')
        return {'txn_id': f"TXN{index:06d}", 'from_account': from_acc, 'to_account': to_acc,
                'amount': random.randint(min_a, max_a), 'channel': channel, 'timestamp': timestamp, 'type': 'normal'}

    def _generate_fraud_transaction(self, index: int, scenario: dict) -> dict:
        p = scenario['pattern']
        return {'txn_id': f"FRD{index:06d}", 'from_account': p['from_account'], 'to_account': p['to_account'],
                'amount': p['amount'], 'channel': p['channel'], 'timestamp': p['timestamp'], 'type': scenario['type']}

    def _create_cycle_pattern(self) -> dict:
        return {'from_account': 'ACC0001', 'to_account': 'ACC0002',
                'amount': random.randint(500000, 2000000), 'channel': 'NEFT',
                'timestamp': (datetime.now() - timedelta(hours=48)).strftime('%Y-%m-%d %H:%M:%S')}

    def _create_structuring_pattern(self) -> dict:
        return {'from_account': 'ACC0005', 'to_account': f"ACC{random.randint(100, 200):04d}",
                'amount': 45000 + random.randint(-5000, 5000), 'channel': 'UPI',
                'timestamp': (datetime.now() - timedelta(hours=12)).strftime('%Y-%m-%d %H:%M:%S')}

    def _create_layering_pattern(self) -> dict:
        return {'from_account': 'ACC0008', 'to_account': random.choice(['ACC0009', 'ACC0010', 'ACC0011', 'ACC0012']),
                'amount': random.randint(100000, 800000), 'channel': 'RTGS',
                'timestamp': (datetime.now() - timedelta(minutes=random.randint(5, 60))).strftime('%Y-%m-%d %H:%M:%S')}

    def _create_dormant_pattern(self) -> dict:
        return {'from_account': 'ACC0013', 'to_account': f"ACC{random.randint(200, 300):04d}",
                'amount': random.randint(200000, 1500000), 'channel': 'NEFT',
                'timestamp': (datetime.now() - timedelta(hours=6)).strftime('%Y-%m-%d %H:%M:%S')}

    def _create_mule_pattern(self) -> dict:
        return {'from_account': 'ACC0016', 'to_account': random.choice(['ACC0017', 'ACC0018', 'ACC0019']),
                'amount': random.randint(50000, 300000), 'channel': 'UPI',
                'timestamp': (datetime.now() - timedelta(minutes=random.randint(15, 180))).strftime('%Y-%m-%d %H:%M:%S')}

    def save_to_csv(self):
        print("Saving to CSV files...")
        pd.DataFrame(self.accounts).to_csv('accounts.csv', index=False)
        pd.DataFrame(self.transactions).to_csv('transactions.csv', index=False)
        print(f"Saved {len(self.accounts)} accounts to accounts.csv")
        print(f"Saved {len(self.transactions)} transactions to transactions.csv")

    def load_to_neo4j(self):
        if not NEO4J_AVAILABLE or neo4j is None:
            print("Neo4j not available — skipping load")
            return False
        print("Loading data into Neo4j...")
        try:
            neo4j.run("MATCH (n) DETACH DELETE n")
            for account in self.accounts:
                neo4j.run("""
                    MERGE (a:Account {id: $id})
                    SET a.name = $name, a.account_type = $type, a.city = $city,
                        a.bank = $bank, a.opening_date = $opening_date,
                        a.initial_balance = $initial_balance, a.current_balance = $current_balance,
                        a.risk_score = $risk_score, a.status = $status,
                        a.last_seen = $last_transaction
                """,
                id=account['account_id'], name=account['customer_name'], type=account['account_type'],
                city=account['city'], bank=account['bank'], opening_date=account['opening_date'],
                initial_balance=account['initial_balance'], current_balance=account['current_balance'],
                risk_score=account['risk_score'], status=account['status'],
                last_transaction=account['last_transaction'])
            for txn in self.transactions:
                neo4j.run("""
                    MATCH (a:Account {id: $from_id}), (b:Account {id: $to_id})
                    CREATE (a)-[r:TRANSFERRED]->(b)
                    SET r.txn_id = $txn_id, r.amount = $amount, r.channel = $channel, r.timestamp = $timestamp
                """,
                from_id=txn['from_account'], to_id=txn['to_account'],
                txn_id=txn['txn_id'], amount=txn['amount'], channel=txn['channel'], timestamp=txn['timestamp'])
            print(f"Loaded {len(self.accounts)} accounts and {len(self.transactions)} transactions into Neo4j")
            return True
        except Exception as e:
            print(f"Failed to load data into Neo4j: {e}")
            return False


def main():
    generator = FraudDataGenerator()
    accounts = generator.generate_accounts(501)
    transactions = generator.generate_transactions(10058)
    generator.save_to_csv()
    try:
        success = generator.load_to_neo4j()
        if success:
            print("\n" + "="*50)
            print("GRAPHSHIELD DATA GENERATION COMPLETE!")
            print("="*50)
            print(f"Accounts: {len(accounts)}")
            print(f"Transactions: {len(transactions)}")
            print(f"Fraud Scenarios: 5 types implemented")
            print("="*50)
    except Exception as e:
        print(f"Neo4j loading failed: {e}")
        print("CSV files saved — use demo_setup.py for manual Neo4j loading")


if __name__ == "__main__":
    main()
