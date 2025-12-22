"""
Configuration settings for the fraud detection system.
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)


@dataclass
class ModelConfig:
    """Configuration for the fraud detection model."""
    
    # Model hyperparameters
    random_state: int = 42
    test_size: float = 0.2
    
    # Logistic Regression parameters
    C: float = 1.0  # Regularization strength (inverse)
    max_iter: int = 1000
    solver: str = "lbfgs"
    
    # Class imbalance handling
    use_class_weight: bool = True  # Use sklearn's class_weight='balanced'
    use_smote: bool = False  # Use SMOTE oversampling (alternative approach)
    smote_sampling_strategy: float = 0.5  # Target minority ratio when using SMOTE
    
    # Feature scaling
    scale_features: bool = True
    
    # Model persistence
    model_path: Path = field(default_factory=lambda: MODELS_DIR / "fraud_detector.joblib")
    preprocessor_path: Path = field(default_factory=lambda: MODELS_DIR / "preprocessor.joblib")


@dataclass
class DataConfig:
    """Configuration for data loading and processing."""
    
    # Kaggle dataset info
    kaggle_dataset: str = "mlg-ulb/creditcardfraud"
    data_filename: str = "creditcard.csv"
    
    # Local paths
    raw_data_path: Path = field(default_factory=lambda: DATA_DIR / "creditcard.csv")
    
    # Feature columns (V1-V28 are PCA-transformed features, Amount and Time are original)
    target_column: str = "Class"
    time_column: str = "Time"
    amount_column: str = "Amount"
    
    # Features to scale (Amount needs scaling, V1-V28 are already scaled from PCA)
    features_to_scale: list = field(default_factory=lambda: ["Amount", "Time"])


@dataclass
class APIConfig:
    """Configuration for the FastAPI service."""
    
    host: str = "0.0.0.0"
    port: int = 8000
    title: str = "Fraud Detection API"
    description: str = "API for detecting fraudulent credit card transactions"
    version: str = "1.0.0"
    
    # Prediction threshold
    fraud_threshold: float = 0.5


# Default configurations
model_config = ModelConfig()
data_config = DataConfig()
api_config = APIConfig()
