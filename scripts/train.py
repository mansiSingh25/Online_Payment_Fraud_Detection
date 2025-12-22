#!/usr/bin/env python3
"""
Training script for the fraud detection model.

Usage:
    python scripts/train.py [--data-path PATH] [--use-smote] [--no-class-weight]

Examples:
    # Train with default settings (class weights)
    python scripts/train.py

    # Train with SMOTE oversampling
    python scripts/train.py --use-smote

    # Train with synthetic data (for testing)
    python scripts/train.py --use-synthetic
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from loguru import logger
import numpy as np

from src.config import model_config, data_config
from src.data_loader import load_data, get_features_and_target, create_sample_data, validate_data
from src.preprocessing import prepare_data
from src.model import FraudDetector, find_optimal_threshold
from src.evaluation import evaluate_model, log_evaluation_summary, get_classification_report


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Train fraud detection model")
    
    parser.add_argument(
        "--data-path",
        type=Path,
        default=data_config.raw_data_path,
        help="Path to the credit card CSV file"
    )
    parser.add_argument(
        "--use-smote",
        action="store_true",
        default=False,
        help="Use SMOTE oversampling instead of class weights"
    )
    parser.add_argument(
        "--no-class-weight",
        action="store_true",
        default=False,
        help="Disable class weight balancing"
    )
    parser.add_argument(
        "--use-synthetic",
        action="store_true",
        default=False,
        help="Use synthetic data for testing (no real data required)"
    )
    parser.add_argument(
        "--n-samples",
        type=int,
        default=50000,
        help="Number of synthetic samples (only used with --use-synthetic)"
    )
    parser.add_argument(
        "--C",
        type=float,
        default=model_config.C,
        help="Regularization parameter (inverse strength)"
    )
    parser.add_argument(
        "--test-size",
        type=float,
        default=model_config.test_size,
        help="Proportion of data for testing"
    )
    parser.add_argument(
        "--optimize-threshold",
        action="store_true",
        default=False,
        help="Find optimal classification threshold"
    )
    
    return parser.parse_args()


def main():
    """Main training function."""
    args = parse_args()
    
    logger.info("=" * 60)
    logger.info("FRAUD DETECTION MODEL TRAINING")
    logger.info("=" * 60)
    
    # Load data
    if args.use_synthetic:
        logger.info("Using synthetic data for training")
        df = create_sample_data(n_samples=args.n_samples, fraud_ratio=0.00173)
    else:
        try:
            df = load_data(filepath=args.data_path, download_if_missing=True)
        except (FileNotFoundError, RuntimeError) as e:
            logger.warning(f"Could not load real data: {e}")
            logger.info("Falling back to synthetic data...")
            df = create_sample_data(n_samples=args.n_samples, fraud_ratio=0.00173)
    
    # Validate data
    validate_data(df)
    
    # Get features and target
    X, y = get_features_and_target(df)
    
    logger.info(f"Features shape: {X.shape}")
    logger.info(f"Target distribution:")
    logger.info(f"  Legitimate (0): {(y == 0).sum():,}")
    logger.info(f"  Fraud (1):      {(y == 1).sum():,}")
    
    # Prepare data (split and preprocess)
    X_train, X_test, y_train, y_test, preprocessor = prepare_data(
        X, y,
        test_size=args.test_size,
        random_state=model_config.random_state
    )
    
    # Determine class imbalance handling strategy
    use_class_weight = not args.no_class_weight and not args.use_smote
    use_smote = args.use_smote
    
    logger.info(f"\nClass imbalance handling:")
    logger.info(f"  Class weights: {use_class_weight}")
    logger.info(f"  SMOTE: {use_smote}")
    
    # Initialize and train model
    model = FraudDetector(
        C=args.C,
        use_class_weight=use_class_weight,
        use_smote=use_smote,
        random_state=model_config.random_state
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate on test set
    logger.info("\n" + "=" * 60)
    logger.info("EVALUATION ON TEST SET")
    logger.info("=" * 60)
    
    y_pred = model.predict(X_test)
    y_proba = model.predict_fraud_probability(X_test)
    
    # Calculate metrics
    metrics = evaluate_model(y_test, y_pred, y_proba)
    
    # Log results
    log_evaluation_summary(metrics)
    
    # Print full evaluation
    print("\n" + str(metrics))
    
    # Print classification report
    print("\nClassification Report:")
    print(get_classification_report(y_test, y_pred))
    
    # Optional: Find optimal threshold
    if args.optimize_threshold:
        logger.info("\nFinding optimal threshold...")
        optimal_threshold, best_f1 = find_optimal_threshold(y_test, y_proba, metric="f1")
        
        # Re-evaluate with optimal threshold
        y_pred_optimal = model.predict_with_threshold(X_test, threshold=optimal_threshold)
        metrics_optimal = evaluate_model(y_test, y_pred_optimal, y_proba)
        
        logger.info(f"\nWith optimal threshold ({optimal_threshold:.2f}):")
        log_evaluation_summary(metrics_optimal)
    
    # Feature importance
    logger.info("\nTop 10 Most Important Features:")
    feature_names = list(X.columns)
    importance = model.get_feature_importance(feature_names, top_n=10)
    for name, score in importance.items():
        logger.info(f"  {name}: {score:.4f}")
    
    # Save model and preprocessor
    logger.info("\nSaving model and preprocessor...")
    model.save()
    preprocessor.save()
    
    logger.info("\n" + "=" * 60)
    logger.info("TRAINING COMPLETE")
    logger.info("=" * 60)
    logger.info(f"Model saved to: {model_config.model_path}")
    logger.info(f"Preprocessor saved to: {model_config.preprocessor_path}")
    
    return metrics


if __name__ == "__main__":
    main()
