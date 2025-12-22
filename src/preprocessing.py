"""
Preprocessing pipeline for fraud detection.
"""

from typing import Tuple, Optional, List
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.model_selection import train_test_split
import joblib
from loguru import logger

from src.config import model_config, data_config, MODELS_DIR


class FraudPreprocessor:
    """
    Preprocessing pipeline for credit card fraud detection.
    
    Handles:
    - Feature scaling (Amount and Time columns)
    - Optional feature engineering
    - Train/test splitting
    """
    
    def __init__(
        self,
        features_to_scale: Optional[List[str]] = None,
        use_robust_scaler: bool = True
    ):
        """
        Initialize the preprocessor.
        
        Args:
            features_to_scale: List of feature names to scale. 
                              Defaults to ['Amount', 'Time'].
            use_robust_scaler: If True, use RobustScaler (better for outliers).
                              If False, use StandardScaler.
        """
        self.features_to_scale = features_to_scale or data_config.features_to_scale
        self.use_robust_scaler = use_robust_scaler
        
        # Initialize scaler
        if use_robust_scaler:
            self.scaler = RobustScaler()
        else:
            self.scaler = StandardScaler()
        
        self.is_fitted = False
        self.feature_names: Optional[List[str]] = None
    
    def fit(self, X: pd.DataFrame) -> "FraudPreprocessor":
        """
        Fit the preprocessor on training data.
        
        Args:
            X: Training features DataFrame
            
        Returns:
            self
        """
        logger.info("Fitting preprocessor...")
        
        # Store feature names
        self.feature_names = list(X.columns)
        
        # Fit scaler on specified columns
        if self.features_to_scale:
            cols_to_fit = [c for c in self.features_to_scale if c in X.columns]
            if cols_to_fit:
                self.scaler.fit(X[cols_to_fit])
                logger.info(f"Fitted scaler on columns: {cols_to_fit}")
        
        self.is_fitted = True
        return self
    
    def transform(self, X: pd.DataFrame) -> np.ndarray:
        """
        Transform features using the fitted preprocessor.
        
        Args:
            X: Features DataFrame
            
        Returns:
            Transformed features as numpy array
        """
        if not self.is_fitted:
            raise RuntimeError("Preprocessor must be fitted before transform")
        
        X_transformed = X.copy()
        
        # Scale specified columns
        if self.features_to_scale:
            cols_to_scale = [c for c in self.features_to_scale if c in X.columns]
            if cols_to_scale:
                X_transformed[cols_to_scale] = self.scaler.transform(X[cols_to_scale])
        
        return X_transformed.values
    
    def fit_transform(self, X: pd.DataFrame) -> np.ndarray:
        """
        Fit and transform in one step.
        
        Args:
            X: Features DataFrame
            
        Returns:
            Transformed features as numpy array
        """
        self.fit(X)
        return self.transform(X)
    
    def save(self, filepath: Optional[Path] = None) -> Path:
        """
        Save the preprocessor to disk.
        
        Args:
            filepath: Path to save the preprocessor. Defaults to config path.
            
        Returns:
            Path where the preprocessor was saved
        """
        filepath = filepath or model_config.preprocessor_path
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        joblib.dump(self, filepath)
        logger.info(f"Preprocessor saved to {filepath}")
        
        return filepath
    
    @classmethod
    def load(cls, filepath: Optional[Path] = None) -> "FraudPreprocessor":
        """
        Load a preprocessor from disk.
        
        Args:
            filepath: Path to load the preprocessor from. Defaults to config path.
            
        Returns:
            Loaded FraudPreprocessor instance
        """
        filepath = filepath or model_config.preprocessor_path
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Preprocessor not found at {filepath}")
        
        preprocessor = joblib.load(filepath)
        logger.info(f"Preprocessor loaded from {filepath}")
        
        return preprocessor


def prepare_data(
    X: pd.DataFrame,
    y: pd.Series,
    test_size: float = model_config.test_size,
    random_state: int = model_config.random_state,
    stratify: bool = True
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, FraudPreprocessor]:
    """
    Prepare data for training: split and preprocess.
    
    Args:
        X: Features DataFrame
        y: Target Series
        test_size: Proportion of data for testing
        random_state: Random seed for reproducibility
        stratify: If True, maintain class distribution in splits
        
    Returns:
        Tuple of (X_train, X_test, y_train, y_test, preprocessor)
    """
    logger.info(f"Preparing data with test_size={test_size}, stratify={stratify}")
    
    # Split data
    stratify_arg = y if stratify else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify_arg
    )
    
    logger.info(f"Train set: {len(X_train):,} samples")
    logger.info(f"Test set: {len(X_test):,} samples")
    
    # Initialize and fit preprocessor
    preprocessor = FraudPreprocessor()
    
    # Fit on training data only
    X_train_processed = preprocessor.fit_transform(X_train)
    
    # Transform test data
    X_test_processed = preprocessor.transform(X_test)
    
    return (
        X_train_processed,
        X_test_processed,
        y_train.values,
        y_test.values,
        preprocessor
    )


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add time-based features (optional feature engineering).
    
    The Time column represents seconds elapsed since first transaction.
    We can extract cyclical features representing time of day.
    
    Args:
        df: DataFrame with Time column
        
    Returns:
        DataFrame with additional time features
    """
    df = df.copy()
    
    if "Time" in df.columns:
        # Convert to hours (cyclical)
        seconds_in_day = 24 * 60 * 60
        time_of_day = df["Time"] % seconds_in_day
        hours = time_of_day / 3600
        
        # Cyclical encoding
        df["Time_sin"] = np.sin(2 * np.pi * hours / 24)
        df["Time_cos"] = np.cos(2 * np.pi * hours / 24)
        
        logger.info("Added cyclical time features: Time_sin, Time_cos")
    
    return df


def add_amount_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add amount-based features (optional feature engineering).
    
    Args:
        df: DataFrame with Amount column
        
    Returns:
        DataFrame with additional amount features
    """
    df = df.copy()
    
    if "Amount" in df.columns:
        # Log-transformed amount (helps with skewed distribution)
        df["Amount_log"] = np.log1p(df["Amount"])
        
        logger.info("Added amount feature: Amount_log")
    
    return df
