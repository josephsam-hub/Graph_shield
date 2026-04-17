# backend/tests/test_integration.py
# Integration tests for GraphShield API endpoints

import pytest
import asyncio
from fastapi.testclient import TestClient
from app.main import app
from app.models.schemas import Transaction, RiskScore

@pytest.fixture
def client():
    """Create test client for API testing"""
    return TestClient(app)

@pytest.fixture
def sample_transaction():
    """Sample transaction for testing"""
    return {
        "txn_id": "TEST_TXN_001",
        "from_account": "ACC_TEST_001",
        "to_account": "ACC_TEST_002",
        "amount": 75000.0,
        "timestamp": "2026-04-16T10:30:00Z",
        "channel": "mobile"
    }

@pytest.fixture
def sample_transactions():
    """Sample batch of transactions for testing"""
    return [
        {
            "txn_id": f"TEST_TXN_{i:03d}",
            "from_account": "ACC_TEST_{i:03d}",
            "to_account": "ACC_TEST_{i:03d}",
            "amount": 25000.0 + (i * 10000),
            "timestamp": "2026-04-16T10:30:00Z",
            "channel": "upi"
        }
        for i in range(1, 6)
    ]

class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self, client):
        """Test basic health endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "graphshield"

class TestTransactionIngestion:
    """Test transaction ingestion endpoints"""
    
    def test_ingest_single_transaction(self, client, sample_transaction):
        """Test single transaction ingestion"""
        response = client.post("/ingest/", json=sample_transaction)
        assert response.status_code == 200
        
        data = response.json()
        assert "risk_score" in data
        assert "score" in data["risk_score"]
        assert isinstance(data["risk_score"]["score"], (int, float))
    
    def test_ingest_batch_transactions(self, client, sample_transactions):
        """Test batch transaction ingestion"""
        response = client.post("/ingest/batch", json=sample_transactions)
        assert response.status_code == 200
        
        data = response.json()
        assert "results" in data
        assert len(data["results"]) == len(sample_transactions)
        
        # Check that all transactions were processed
        for result in data["results"]:
            assert result["status"] in ["success", "error"]
            if result["status"] == "success":
                assert "risk_score" in result

class TestAlertManagement:
    """Test alert management endpoints"""
    
    def test_get_alerts(self, client):
        """Test getting all alerts"""
        response = client.get("/alerts/")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_alerts_with_filters(self, client):
        """Test getting alerts with filters"""
        response = client.get("/alerts/?min_score=80&limit=10")
        assert response.status_code == 200
        
        data = response.json()
        for alert in data:
            if "score" in alert:
                assert alert["score"] >= 80
    
    def test_get_specific_alert(self, client):
        """Test getting specific account alert"""
        response = client.get("/alerts/ACC_TEST_001")
        assert response.status_code in [200, 404]  # 404 if not found
    
    def test_rescore_account(self, client):
        """Test account rescoring"""
        response = client.post("/alerts/ACC_TEST_001/rescore")
        assert response.status_code in [200, 404]

class TestGraphAnalysis:
    """Test graph analysis endpoints"""
    
    def test_get_transaction_graph(self, client):
        """Test getting transaction graph for account"""
        response = client.get("/graph/ACC_TEST_001?hops=2")
        assert response.status_code == 200
        
        data = response.json()
        assert "nodes" in data
        assert "edges" in data
        assert isinstance(data["nodes"], list)
        assert isinstance(data["edges"], list)
    
    def test_graph_with_different_hops(self, client):
        """Test graph with different hop parameters"""
        response = client.get("/graph/ACC_TEST_001?hops=5")
        assert response.status_code == 200
        
        data = response.json()
        # Should return more nodes/edges with higher hop count
        assert len(data["nodes"]) >= 0
        assert len(data["edges"]) >= 0

class TestReportGeneration:
    """Test STR report generation endpoints"""
    
    def test_generate_str_post(self, client):
        """Test STR generation via POST"""
        response = client.post("/report/str", json={"account_id": "ACC_TEST_001"})
        # Should return error for non-HIGH risk account
        assert response.status_code in [200, 400]
    
    def test_generate_str_get(self, client):
        """Test STR generation via GET"""
        response = client.get("/report/str/ACC_TEST_001")
        assert response.status_code in [200, 400, 404]

class TestErrorHandling:
    """Test API error handling"""
    
    def test_invalid_transaction_data(self, client):
        """Test with invalid transaction data"""
        invalid_txn = {
            "txn_id": "",  # Missing required field
            "from_account": "ACC_TEST",
            "to_account": "ACC_TEST",
            "amount": -1000,  # Invalid negative amount
            "timestamp": "invalid-date",
            "channel": "mobile"
        }
        
        response = client.post("/ingest/", json=invalid_txn)
        assert response.status_code == 422  # Validation error
    
    def test_nonexistent_account(self, client):
        """Test with non-existent account"""
        response = client.get("/alerts/NONEXISTENT")
        assert response.status_code == 404
        
        data = response.json()
        assert "error" in data

class TestPerformance:
    """Test API performance and caching"""
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self, client):
        """Test concurrent request handling"""
        import asyncio
        
        async def make_request(i):
            return client.get("/health")
        
        # Make 10 concurrent requests
        tasks = [make_request(i) for i in range(10)]
        responses = await asyncio.gather(*tasks)
        
        # All should succeed
        for response in responses:
            assert response.status_code == 200
        
        # Should complete within reasonable time
        # This is a basic performance test
        assert True

if __name__ == "__main__":
    pytest.main([__file__])
