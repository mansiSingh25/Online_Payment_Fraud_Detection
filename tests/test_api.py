"""
Tests for the FastAPI service.
"""

import pytest
import numpy as np
from pathlib import Path
import tempfile
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient

from src.api import app, TransactionFeatures
from src.model import FraudDetector
from src.preprocessing import FraudPreprocessor
from src.data_loader import create_sample_data, get_features_and_target
from src.preprocessing import prepare_data


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def sample_transaction():
    """Create a sample transaction for testing."""
    return {
        "V1": -1.359807, "V2": -0.072781, "V3": 2.536347, "V4": 1.378155,
        "V5": -0.338321, "V6": 0.462388, "V7": 0.239599, "V8": 0.098698,
        "V9": 0.363787, "V10": 0.090794, "V11": -0.551600, "V12": -0.617801,
        "V13": -0.991390, "V14": -0.311169, "V15": 1.468177, "V16": -0.470401,
        "V17": 0.207971, "V18": 0.025791, "V19": 0.403993, "V20": 0.251412,
        "V21": -0.018307, "V22": 0.277838, "V23": -0.110474, "V24": 0.066928,
        "V25": 0.128539, "V26": -0.189115, "V27": 0.133558, "V28": -0.021053,
        "Time": 0.0, "Amount": 149.62
    }


class TestHealthEndpoint:
    """Tests for health endpoint."""
    
    def test_health_check(self, client):
        """Test health check returns 200."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "model_loaded" in data
        assert "version" in data


class TestTransactionFeatures:
    """Tests for TransactionFeatures model."""
    
    def test_valid_transaction(self, sample_transaction):
        """Test valid transaction parsing."""
        transaction = TransactionFeatures(**sample_transaction)
        assert transaction.Amount == 149.62
        assert transaction.Time == 0.0
    
    def test_to_array(self, sample_transaction):
        """Test conversion to numpy array."""
        transaction = TransactionFeatures(**sample_transaction)
        arr = transaction.to_array()
        
        assert isinstance(arr, np.ndarray)
        assert len(arr) == 30  # 28 V features + Time + Amount
    
    def test_negative_amount_rejected(self, sample_transaction):
        """Test that negative amount is rejected."""
        sample_transaction["Amount"] = -100
        with pytest.raises(ValueError):
            TransactionFeatures(**sample_transaction)


class TestPredictEndpoint:
    """Tests for prediction endpoint."""
    
    def test_predict_without_model(self, client, sample_transaction):
        """Test prediction fails gracefully without model."""
        # Note: This test checks behavior when model is not loaded
        response = client.post("/predict", json=sample_transaction)
        # Should either succeed (if model is loaded) or return 503
        assert response.status_code in [200, 503]
    
    def test_predict_response_format(self, client, sample_transaction):
        """Test prediction response format."""
        response = client.post("/predict", json=sample_transaction)
        
        if response.status_code == 200:
            data = response.json()
            assert "is_fraud" in data
            assert "fraud_probability" in data
            assert "risk_level" in data
            assert "inference_time_ms" in data
            assert data["risk_level"] in ["low", "medium", "high"]


class TestBatchPredictEndpoint:
    """Tests for batch prediction endpoint."""
    
    def test_batch_predict(self, client, sample_transaction):
        """Test batch prediction."""
        batch_request = {
            "transactions": [sample_transaction, sample_transaction]
        }
        
        response = client.post("/predict/batch", json=batch_request)
        
        if response.status_code == 200:
            data = response.json()
            assert "predictions" in data
            assert "total_transactions" in data
            assert data["total_transactions"] == 2
    
    def test_batch_max_size(self, client, sample_transaction):
        """Test batch size limits."""
        # Create batch larger than max (1000)
        batch_request = {
            "transactions": [sample_transaction] * 1001
        }
        
        response = client.post("/predict/batch", json=batch_request)
        assert response.status_code == 422  # Validation error


class TestModelInfoEndpoint:
    """Tests for model info endpoint."""
    
    def test_model_info(self, client):
        """Test model info endpoint."""
        response = client.get("/model/info")
        
        # Should either succeed or return 503 if model not loaded
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert "model_type" in data
            assert "parameters" in data
            assert "threshold" in data
