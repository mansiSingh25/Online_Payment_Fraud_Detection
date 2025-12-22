"""
Fraud detection model with class imbalance handling.
"""

from typing import Optional, Dict, Any, Tuple
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.utils.class_weight import compute_class_weight
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
import joblib
from loguru import logger

from src.config import model_config, MODELS_DIR


class FraudDetector:
    """
    Logistic Regression-based fraud detector with class imbalance handling.
    
    Supports two strategies for handling class imbalance:
    1. Class weights: Penalize misclassification of minority class more heavily
    2. SMOTE: Synthetic Minority Over-sampling Technique
    """
    
    def __init__(
        self,
        C: float = model_config.C,
        max_iter: int = model_config.max_iter,
        solver: str = model_config.solver,
        use_class_weight: bool = model_config.use_class_weight,
        use_smote: bool = model_config.use_smote,
        smote_sampling_strategy: float = model_config.smote_sampling_strategy,
        random_state: int = model_config.random_state
    ):
        """
        Initialize the fraud detector.
        
        Args:
            C: Inverse of regularization strength (smaller = stronger regularization)
            max_iter: Maximum iterations for solver convergence
            solver: Algorithm for optimization ('lbfgs', 'liblinear', 'saga')
            use_class_weight: If True, use balanced class weights
            use_smote: If True, apply SMOTE before training
            smote_sampling_strategy: Target ratio of minority to majority class
            random_state: Random seed for reproducibility
        """
        self.C = C
        self.max_iter = max_iter
        self.solver = solver
        self.use_class_weight = use_class_weight
        self.use_smote = use_smote
        self.smote_sampling_strategy = smote_sampling_strategy
        self.random_state = random_state
        
        # Initialize model
        class_weight = "balanced" if use_class_weight else None
        
        self.model = LogisticRegression(
            C=C,
            max_iter=max_iter,
            solver=solver,
            class_weight=class_weight,
            random_state=random_state
        )
        
        # SMOTE sampler (if enabled)
        self.smote = None
        if use_smote:
            self.smote = SMOTE(
                sampling_strategy=smote_sampling_strategy,
                random_state=random_state
            )
        
        self.is_fitted = False
        self.classes_: Optional[np.ndarray] = None
        self.feature_importances_: Optional[np.ndarray] = None
    
    def fit(
        self,
        X: np.ndarray,
        y: np.ndarray,
        sample_weight: Optional[np.ndarray] = None
    ) -> "FraudDetector":
        """
        Train the fraud detection model.
        
        Args:
            X: Training features (n_samples, n_features)
            y: Training labels (n_samples,)
            sample_weight: Optional sample weights
            
        Returns:
            self
        """
        logger.info("Training fraud detector...")
        logger.info(f"Training samples: {len(X):,}")
        logger.info(f"Class distribution: {dict(zip(*np.unique(y, return_counts=True)))}")
        
        X_train, y_train = X, y
        
        # Apply SMOTE if enabled
        if self.use_smote and self.smote is not None:
            logger.info("Applying SMOTE oversampling...")
            X_train, y_train = self.smote.fit_resample(X, y)
            logger.info(f"After SMOTE: {len(X_train):,} samples")
            logger.info(f"New class distribution: {dict(zip(*np.unique(y_train, return_counts=True)))}")
        
        # Train the model
        self.model.fit(X_train, y_train, sample_weight=sample_weight)
        
        self.is_fitted = True
        self.classes_ = self.model.classes_
        
        # Store feature importances (absolute coefficients for logistic regression)
        self.feature_importances_ = np.abs(self.model.coef_[0])
        
        logger.info("Training complete")
        logger.info(f"Model intercept: {self.model.intercept_[0]:.4f}")
        
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict class labels.
        
        Args:
            X: Features (n_samples, n_features)
            
        Returns:
            Predicted labels (n_samples,)
        """
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before prediction")
        
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Predict class probabilities.
        
        Args:
            X: Features (n_samples, n_features)
            
        Returns:
            Class probabilities (n_samples, n_classes)
        """
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before prediction")
        
        return self.model.predict_proba(X)
    
    def predict_fraud_probability(self, X: np.ndarray) -> np.ndarray:
        """
        Get probability of fraud (class 1).
        
        Args:
            X: Features (n_samples, n_features)
            
        Returns:
            Fraud probabilities (n_samples,)
        """
        proba = self.predict_proba(X)
        # Index 1 corresponds to the fraud class
        fraud_idx = np.where(self.classes_ == 1)[0][0]
        return proba[:, fraud_idx]
    
    def predict_with_threshold(
        self,
        X: np.ndarray,
        threshold: float = 0.5
    ) -> np.ndarray:
        """
        Predict with custom probability threshold.
        
        Lowering the threshold increases recall (catches more fraud)
        but may increase false positives.
        
        Args:
            X: Features (n_samples, n_features)
            threshold: Probability threshold for fraud classification
            
        Returns:
            Predicted labels (n_samples,)
        """
        fraud_proba = self.predict_fraud_probability(X)
        return (fraud_proba >= threshold).astype(int)
    
    def get_feature_importance(
        self,
        feature_names: Optional[list] = None,
        top_n: Optional[int] = None
    ) -> Dict[str, float]:
        """
        Get feature importances (absolute coefficient values).
        
        Args:
            feature_names: List of feature names
            top_n: Return only top N features
            
        Returns:
            Dictionary mapping feature names to importance scores
        """
        if self.feature_importances_ is None:
            raise RuntimeError("Model must be fitted first")
        
        if feature_names is None:
            feature_names = [f"feature_{i}" for i in range(len(self.feature_importances_))]
        
        # Create importance dict
        importance = dict(zip(feature_names, self.feature_importances_))
        
        # Sort by importance
        importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))
        
        if top_n is not None:
            importance = dict(list(importance.items())[:top_n])
        
        return importance
    
    def get_params(self) -> Dict[str, Any]:
        """Get model parameters."""
        return {
            "C": self.C,
            "max_iter": self.max_iter,
            "solver": self.solver,
            "use_class_weight": self.use_class_weight,
            "use_smote": self.use_smote,
            "smote_sampling_strategy": self.smote_sampling_strategy,
            "random_state": self.random_state
        }
    
    def save(self, filepath: Optional[Path] = None) -> Path:
        """
        Save the model to disk.
        
        Args:
            filepath: Path to save the model. Defaults to config path.
            
        Returns:
            Path where the model was saved
        """
        filepath = filepath or model_config.model_path
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        joblib.dump(self, filepath)
        logger.info(f"Model saved to {filepath}")
        
        return filepath
    
    @classmethod
    def load(cls, filepath: Optional[Path] = None) -> "FraudDetector":
        """
        Load a model from disk.
        
        Args:
            filepath: Path to load the model from. Defaults to config path.
            
        Returns:
            Loaded FraudDetector instance
        """
        filepath = filepath or model_config.model_path
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Model not found at {filepath}")
        
        model = joblib.load(filepath)
        logger.info(f"Model loaded from {filepath}")
        
        return model


def find_optimal_threshold(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    metric: str = "f1"
) -> Tuple[float, float]:
    """
    Find the optimal probability threshold for classification.
    
    Args:
        y_true: True labels
        y_proba: Predicted probabilities for positive class
        metric: Metric to optimize ('f1', 'precision', 'recall')
        
    Returns:
        Tuple of (optimal_threshold, best_metric_value)
    """
    from sklearn.metrics import f1_score, precision_score, recall_score
    
    metric_funcs = {
        "f1": f1_score,
        "precision": precision_score,
        "recall": recall_score
    }
    
    if metric not in metric_funcs:
        raise ValueError(f"Unknown metric: {metric}. Choose from {list(metric_funcs.keys())}")
    
    metric_func = metric_funcs[metric]
    
    thresholds = np.arange(0.1, 0.91, 0.05)
    best_threshold = 0.5
    best_score = 0
    
    for threshold in thresholds:
        y_pred = (y_proba >= threshold).astype(int)
        score = metric_func(y_true, y_pred, zero_division=0)
        
        if score > best_score:
            best_score = score
            best_threshold = threshold
    
    logger.info(f"Optimal threshold for {metric}: {best_threshold:.2f} (score: {best_score:.4f})")
    
    return best_threshold, best_score
