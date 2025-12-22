"""
Data loading utilities for the fraud detection system.
"""

import os
import subprocess
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
import numpy as np
from loguru import logger

from src.config import data_config, DATA_DIR


def download_kaggle_dataset(
    dataset: str = data_config.kaggle_dataset,
    output_dir: Path = DATA_DIR
) -> Path:
    """
    Download dataset from Kaggle.
    
    Requires Kaggle API credentials to be configured:
    - Set KAGGLE_USERNAME and KAGGLE_KEY environment variables, or
    - Place kaggle.json in ~/.kaggle/
    
    Args:
        dataset: Kaggle dataset identifier (e.g., 'mlg-ulb/creditcardfraud')
        output_dir: Directory to save the downloaded data
        
    Returns:
        Path to the downloaded data directory
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Downloading dataset '{dataset}' from Kaggle...")
    
    try:
        cmd = [
            "kaggle", "datasets", "download",
            "-d", dataset,
            "-p", str(output_dir),
            "--unzip"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info(f"Dataset downloaded successfully to {output_dir}")
        return output_dir
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to download dataset: {e.stderr}")
        raise RuntimeError(
            f"Failed to download Kaggle dataset. "
            f"Ensure Kaggle API credentials are configured. Error: {e.stderr}"
        )
    except FileNotFoundError:
        raise RuntimeError(
            "Kaggle CLI not found. Install with: pip install kaggle"
        )


def load_data(
    filepath: Optional[Path] = None,
    download_if_missing: bool = False
) -> pd.DataFrame:
    """
    Load the credit card fraud dataset.
    
    Args:
        filepath: Path to the CSV file. If None, uses default from config.
        download_if_missing: If True, download from Kaggle if file doesn't exist.
        
    Returns:
        DataFrame containing the credit card transactions
    """
    filepath = Path(filepath) if filepath else data_config.raw_data_path
    
    if not filepath.exists():
        if download_if_missing:
            logger.info(f"Data file not found at {filepath}. Attempting download...")
            download_kaggle_dataset()
        else:
            raise FileNotFoundError(
                f"Data file not found at {filepath}. "
                f"Either provide the file or set download_if_missing=True"
            )
    
    logger.info(f"Loading data from {filepath}...")
    df = pd.read_csv(filepath)
    
    logger.info(f"Loaded {len(df):,} transactions")
    logger.info(f"Features: {list(df.columns)}")
    
    # Log class distribution
    class_counts = df[data_config.target_column].value_counts()
    fraud_rate = class_counts[1] / len(df) * 100
    logger.info(f"Class distribution: {class_counts.to_dict()}")
    logger.info(f"Fraud rate: {fraud_rate:.4f}%")
    
    return df


def get_features_and_target(
    df: pd.DataFrame,
    target_column: str = data_config.target_column
) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Split DataFrame into features and target.
    
    Args:
        df: Input DataFrame
        target_column: Name of the target column
        
    Returns:
        Tuple of (features DataFrame, target Series)
    """
    X = df.drop(columns=[target_column])
    y = df[target_column]
    
    return X, y


def create_sample_data(n_samples: int = 1000, fraud_ratio: float = 0.01) -> pd.DataFrame:
    """
    Create synthetic sample data for testing (mimics credit card dataset structure).
    
    This is useful for testing when the actual dataset is not available.
    
    Args:
        n_samples: Total number of samples
        fraud_ratio: Proportion of fraudulent transactions
        
    Returns:
        DataFrame with synthetic transaction data
    """
    np.random.seed(42)
    
    n_fraud = int(n_samples * fraud_ratio)
    n_legitimate = n_samples - n_fraud
    
    # Generate features (V1-V28 simulate PCA components)
    feature_names = [f"V{i}" for i in range(1, 29)]
    
    # Legitimate transactions - centered around 0
    legitimate_features = np.random.randn(n_legitimate, 28) * 1.5
    
    # Fraudulent transactions - slightly different distribution
    fraud_features = np.random.randn(n_fraud, 28) * 2.5 + 0.5
    
    # Combine
    features = np.vstack([legitimate_features, fraud_features])
    
    # Add Time (seconds elapsed)
    time_col = np.random.uniform(0, 172800, n_samples)  # ~2 days in seconds
    
    # Add Amount (transaction amount)
    legitimate_amounts = np.abs(np.random.exponential(50, n_legitimate))
    fraud_amounts = np.abs(np.random.exponential(200, n_fraud))
    amount_col = np.concatenate([legitimate_amounts, fraud_amounts])
    
    # Create labels
    labels = np.array([0] * n_legitimate + [1] * n_fraud)
    
    # Create DataFrame
    df = pd.DataFrame(features, columns=feature_names)
    df["Time"] = time_col
    df["Amount"] = amount_col
    df["Class"] = labels
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    logger.info(f"Created synthetic dataset with {n_samples} samples ({n_fraud} fraud)")
    
    return df


def validate_data(df: pd.DataFrame) -> bool:
    """
    Validate that the DataFrame has the expected structure.
    
    Args:
        df: DataFrame to validate
        
    Returns:
        True if valid, raises ValueError otherwise
    """
    required_columns = [f"V{i}" for i in range(1, 29)] + ["Time", "Amount", "Class"]
    
    missing_columns = set(required_columns) - set(df.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    
    if df[data_config.target_column].nunique() != 2:
        raise ValueError("Target column must have exactly 2 classes")
    
    if df.isnull().any().any():
        null_counts = df.isnull().sum()
        logger.warning(f"Data contains null values: {null_counts[null_counts > 0].to_dict()}")
    
    logger.info("Data validation passed")
    return True
