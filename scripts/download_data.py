#!/usr/bin/env python3
"""
Script to download the credit card fraud dataset from Kaggle.

Prerequisites:
    1. Install kaggle: pip install kaggle
    2. Set up Kaggle API credentials:
       - Go to https://www.kaggle.com/account
       - Click "Create New API Token"
       - Place kaggle.json in ~/.kaggle/ or set environment variables:
         export KAGGLE_USERNAME=your_username
         export KAGGLE_KEY=your_api_key

Usage:
    python scripts/download_data.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from loguru import logger
from src.data_loader import download_kaggle_dataset, load_data, validate_data
from src.config import DATA_DIR


def main():
    """Download the Kaggle credit card fraud dataset."""
    logger.info("Downloading Credit Card Fraud Dataset")
    logger.info("=" * 50)
    
    try:
        # Download dataset
        download_kaggle_dataset()
        
        # Verify download
        logger.info("\nVerifying download...")
        df = load_data()
        validate_data(df)
        
        logger.info("\n" + "=" * 50)
        logger.info("Download successful!")
        logger.info(f"Data saved to: {DATA_DIR}")
        logger.info(f"Total transactions: {len(df):,}")
        
    except RuntimeError as e:
        logger.error(f"\nError: {e}")
        logger.info("\nTo download the dataset manually:")
        logger.info("1. Go to: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud")
        logger.info("2. Download creditcard.csv")
        logger.info(f"3. Place it in: {DATA_DIR}")
        sys.exit(1)


if __name__ == "__main__":
    main()
