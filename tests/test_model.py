"""
Tests for the fraud detection model.
"""

import pytest
import numpy as np
import pandas as pd
from pathlib import Path
import tempfile

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.model import FraudDetector, find_optimal_threshold
from src.data_loader import create_sample_data, get_features_and_target
from src.preprocessing import FraudPreprocessor, prepare_data
from src.evaluation import evaluate_model, EvaluationMetrics


@pytest.fixture
def sample_data():
    """Create sample data for testing."""
    df = create_sample_data(n_samples=1000, fraud_ratio=0.05)
    return df


@pytest.fixture
def prepared_data(sample_data):
    """Prepare data for model training."""
    X, y = get_features_and_target(sample_data)
    X_train, X_test, y_train, y_test, preprocessor = prepare_data(X, y, test_size=0.2)
    return X_train, X_test, y_train, y_test, preprocessor


@pytest.fixture
def trained_model(prepared_data):
    """Train a model for testing."""
    X_train, X_test, y_train, y_test, _ = prepared_data
    model = FraudDetector(use_class_weight=True, use_smote=False)
    model.fit(X_train, y_train)
    return model


class TestFraudDetector:
    """Tests for FraudDetector class."""
    
    def test_init_default(self):
        """Test default initialization."""
        model = FraudDetector()
        assert model.C == 1.0
        assert model.use_class_weight is True
        assert model.use_smote is False
        assert model.is_fitted is False
    
    def test_init_with_smote(self):
        """Test initialization with SMOTE."""
        model = FraudDetector(use_smote=True, use_class_weight=False)
        assert model.use_smote is True
        assert model.smote is not None
    
    def test_fit(self, prepared_data):
        """Test model fitting."""
        X_train, _, y_train, _, _ = prepared_data
        model = FraudDetector()
        model.fit(X_train, y_train)
        
        assert model.is_fitted is True
        assert model.classes_ is not None
        assert len(model.classes_) == 2
        assert model.feature_importances_ is not None
    
    def test_predict(self, trained_model, prepared_data):
        """Test prediction."""
        _, X_test, _, _, _ = prepared_data
        predictions = trained_model.predict(X_test)
        
        assert len(predictions) == len(X_test)
        assert set(predictions).issubset({0, 1})
    
    def test_predict_proba(self, trained_model, prepared_data):
        """Test probability prediction."""
        _, X_test, _, _, _ = prepared_data
        proba = trained_model.predict_proba(X_test)
        
        assert proba.shape == (len(X_test), 2)
        assert np.allclose(proba.sum(axis=1), 1.0)
        assert np.all(proba >= 0) and np.all(proba <= 1)
    
    def test_predict_fraud_probability(self, trained_model, prepared_data):
        """Test fraud probability prediction."""
        _, X_test, _, _, _ = prepared_data
        fraud_proba = trained_model.predict_fraud_probability(X_test)
        
        assert len(fraud_proba) == len(X_test)
        assert np.all(fraud_proba >= 0) and np.all(fraud_proba <= 1)
    
    def test_predict_with_threshold(self, trained_model, prepared_data):
        """Test prediction with custom threshold."""
        _, X_test, _, _, _ = prepared_data
        
        # Low threshold should predict more fraud
        pred_low = trained_model.predict_with_threshold(X_test, threshold=0.1)
        pred_high = trained_model.predict_with_threshold(X_test, threshold=0.9)
        
        assert pred_low.sum() >= pred_high.sum()
    
    def test_feature_importance(self, trained_model):
        """Test feature importance extraction."""
        importance = trained_model.get_feature_importance(top_n=5)
        
        assert len(importance) == 5
        assert all(isinstance(v, float) for v in importance.values())
    
    def test_save_and_load(self, trained_model):
        """Test model persistence."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test_model.joblib"
            
            # Save
            trained_model.save(filepath)
            assert filepath.exists()
            
            # Load
            loaded_model = FraudDetector.load(filepath)
            assert loaded_model.is_fitted is True
            assert loaded_model.C == trained_model.C
    
    def test_unfitted_model_raises_error(self):
        """Test that unfitted model raises error on predict."""
        model = FraudDetector()
        X = np.random.randn(10, 30)
        
        with pytest.raises(RuntimeError):
            model.predict(X)
    
    def test_smote_training(self, prepared_data):
        """Test training with SMOTE."""
        X_train, _, y_train, _, _ = prepared_data
        model = FraudDetector(use_smote=True, use_class_weight=False)
        model.fit(X_train, y_train)
        
        assert model.is_fitted is True


class TestPreprocessor:
    """Tests for FraudPreprocessor class."""
    
    def test_fit_transform(self, sample_data):
        """Test fit_transform."""
        X, _ = get_features_and_target(sample_data)
        preprocessor = FraudPreprocessor()
        
        X_transformed = preprocessor.fit_transform(X)
        
        assert preprocessor.is_fitted is True
        assert X_transformed.shape == X.shape
    
    def test_transform_after_fit(self, sample_data):
        """Test transform after fitting."""
        X, _ = get_features_and_target(sample_data)
        preprocessor = FraudPreprocessor()
        
        preprocessor.fit(X)
        X_transformed = preprocessor.transform(X)
        
        assert X_transformed.shape == X.shape
    
    def test_unfitted_preprocessor_raises_error(self, sample_data):
        """Test that unfitted preprocessor raises error."""
        X, _ = get_features_and_target(sample_data)
        preprocessor = FraudPreprocessor()
        
        with pytest.raises(RuntimeError):
            preprocessor.transform(X)
    
    def test_save_and_load(self, sample_data):
        """Test preprocessor persistence."""
        X, _ = get_features_and_target(sample_data)
        preprocessor = FraudPreprocessor()
        preprocessor.fit(X)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test_preprocessor.joblib"
            
            # Save
            preprocessor.save(filepath)
            assert filepath.exists()
            
            # Load
            loaded = FraudPreprocessor.load(filepath)
            assert loaded.is_fitted is True


class TestEvaluation:
    """Tests for evaluation metrics."""
    
    def test_evaluate_model(self):
        """Test model evaluation."""
        y_true = np.array([0, 0, 1, 1, 0, 1, 0, 0, 1, 0])
        y_pred = np.array([0, 0, 1, 0, 0, 1, 0, 1, 1, 0])
        y_proba = np.array([0.1, 0.2, 0.8, 0.4, 0.1, 0.9, 0.2, 0.6, 0.7, 0.1])
        
        metrics = evaluate_model(y_true, y_pred, y_proba)
        
        assert isinstance(metrics, EvaluationMetrics)
        assert 0 <= metrics.accuracy <= 1
        assert 0 <= metrics.precision <= 1
        assert 0 <= metrics.recall <= 1
        assert 0 <= metrics.f1 <= 1
        assert 0 <= metrics.roc_auc <= 1
    
    def test_metrics_to_dict(self):
        """Test metrics conversion to dict."""
        y_true = np.array([0, 0, 1, 1])
        y_pred = np.array([0, 0, 1, 0])
        
        metrics = evaluate_model(y_true, y_pred)
        metrics_dict = metrics.to_dict()
        
        assert isinstance(metrics_dict, dict)
        assert "accuracy" in metrics_dict
        assert "precision" in metrics_dict


class TestOptimalThreshold:
    """Tests for threshold optimization."""
    
    def test_find_optimal_threshold(self):
        """Test finding optimal threshold."""
        y_true = np.array([0] * 100 + [1] * 10)
        y_proba = np.concatenate([
            np.random.uniform(0, 0.5, 100),
            np.random.uniform(0.3, 1.0, 10)
        ])
        
        threshold, score = find_optimal_threshold(y_true, y_proba, metric="f1")
        
        assert 0 < threshold < 1
        assert 0 <= score <= 1


class TestDataLoader:
    """Tests for data loading utilities."""
    
    def test_create_sample_data(self):
        """Test synthetic data creation."""
        df = create_sample_data(n_samples=100, fraud_ratio=0.1)
        
        assert len(df) == 100
        assert "Class" in df.columns
        assert df["Class"].sum() == 10  # 10% fraud
    
    def test_get_features_and_target(self, sample_data):
        """Test feature/target splitting."""
        X, y = get_features_and_target(sample_data)
        
        assert "Class" not in X.columns
        assert len(X) == len(y)
        assert y.name == "Class"
