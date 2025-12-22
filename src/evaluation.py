"""
Evaluation metrics for fraud detection.
"""

from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report,
    precision_recall_curve,
    roc_curve
)
from loguru import logger


@dataclass
class EvaluationMetrics:
    """Container for evaluation metrics."""
    
    accuracy: float
    precision: float
    recall: float
    f1: float
    roc_auc: float
    pr_auc: float  # Precision-Recall AUC (better for imbalanced data)
    
    # Confusion matrix components
    true_negatives: int
    false_positives: int
    false_negatives: int
    true_positives: int
    
    # Additional metrics
    specificity: float  # True Negative Rate
    false_positive_rate: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    def __str__(self) -> str:
        """Pretty string representation."""
        lines = [
            "=" * 50,
            "FRAUD DETECTION MODEL EVALUATION",
            "=" * 50,
            "",
            "Classification Metrics:",
            f"  Accuracy:   {self.accuracy:.4f}",
            f"  Precision:  {self.precision:.4f}",
            f"  Recall:     {self.recall:.4f}",
            f"  F1 Score:   {self.f1:.4f}",
            "",
            "Ranking Metrics:",
            f"  ROC-AUC:    {self.roc_auc:.4f}",
            f"  PR-AUC:     {self.pr_auc:.4f}",
            "",
            "Confusion Matrix:",
            f"  True Negatives:  {self.true_negatives:,}",
            f"  False Positives: {self.false_positives:,}",
            f"  False Negatives: {self.false_negatives:,}",
            f"  True Positives:  {self.true_positives:,}",
            "",
            "Additional:",
            f"  Specificity (TNR):      {self.specificity:.4f}",
            f"  False Positive Rate:    {self.false_positive_rate:.4f}",
            "=" * 50
        ]
        return "\n".join(lines)


def evaluate_model(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: Optional[np.ndarray] = None
) -> EvaluationMetrics:
    """
    Comprehensive evaluation of fraud detection model.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        y_proba: Predicted probabilities for positive class (for ROC/PR curves)
        
    Returns:
        EvaluationMetrics object containing all metrics
    """
    # Basic metrics
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    
    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    
    # Specificity and FPR
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    
    # ROC-AUC and PR-AUC (require probabilities)
    if y_proba is not None:
        roc_auc = roc_auc_score(y_true, y_proba)
        pr_auc = average_precision_score(y_true, y_proba)
    else:
        roc_auc = roc_auc_score(y_true, y_pred)
        pr_auc = average_precision_score(y_true, y_pred)
    
    metrics = EvaluationMetrics(
        accuracy=accuracy,
        precision=precision,
        recall=recall,
        f1=f1,
        roc_auc=roc_auc,
        pr_auc=pr_auc,
        true_negatives=int(tn),
        false_positives=int(fp),
        false_negatives=int(fn),
        true_positives=int(tp),
        specificity=specificity,
        false_positive_rate=fpr
    )
    
    return metrics


def get_classification_report(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    target_names: Optional[list] = None
) -> str:
    """
    Get sklearn's classification report.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        target_names: Names for each class
        
    Returns:
        Classification report as string
    """
    if target_names is None:
        target_names = ["Legitimate", "Fraud"]
    
    return classification_report(y_true, y_pred, target_names=target_names)


def get_threshold_metrics(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    thresholds: Optional[np.ndarray] = None
) -> Dict[str, np.ndarray]:
    """
    Calculate metrics across different thresholds.
    
    Useful for threshold tuning and understanding precision-recall tradeoff.
    
    Args:
        y_true: True labels
        y_proba: Predicted probabilities
        thresholds: Thresholds to evaluate. Defaults to 0.1 to 0.9.
        
    Returns:
        Dictionary with arrays of metrics at each threshold
    """
    if thresholds is None:
        thresholds = np.arange(0.1, 0.91, 0.1)
    
    precisions = []
    recalls = []
    f1_scores = []
    
    for threshold in thresholds:
        y_pred = (y_proba >= threshold).astype(int)
        precisions.append(precision_score(y_true, y_pred, zero_division=0))
        recalls.append(recall_score(y_true, y_pred, zero_division=0))
        f1_scores.append(f1_score(y_true, y_pred, zero_division=0))
    
    return {
        "thresholds": thresholds,
        "precision": np.array(precisions),
        "recall": np.array(recalls),
        "f1": np.array(f1_scores)
    }


def get_roc_curve_data(
    y_true: np.ndarray,
    y_proba: np.ndarray
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Get ROC curve data for plotting.
    
    Args:
        y_true: True labels
        y_proba: Predicted probabilities
        
    Returns:
        Tuple of (fpr, tpr, thresholds)
    """
    fpr, tpr, thresholds = roc_curve(y_true, y_proba)
    return fpr, tpr, thresholds


def get_precision_recall_curve_data(
    y_true: np.ndarray,
    y_proba: np.ndarray
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Get Precision-Recall curve data for plotting.
    
    Args:
        y_true: True labels
        y_proba: Predicted probabilities
        
    Returns:
        Tuple of (precision, recall, thresholds)
    """
    precision, recall, thresholds = precision_recall_curve(y_true, y_proba)
    return precision, recall, thresholds


def log_evaluation_summary(metrics: EvaluationMetrics) -> None:
    """
    Log evaluation summary to console.
    
    Args:
        metrics: EvaluationMetrics object
    """
    logger.info("Model Evaluation Results:")
    logger.info(f"  Accuracy:  {metrics.accuracy:.4f}")
    logger.info(f"  Precision: {metrics.precision:.4f}")
    logger.info(f"  Recall:    {metrics.recall:.4f}")
    logger.info(f"  F1 Score:  {metrics.f1:.4f}")
    logger.info(f"  ROC-AUC:   {metrics.roc_auc:.4f}")
    logger.info(f"  PR-AUC:    {metrics.pr_auc:.4f}")
    logger.info(f"  Confusion Matrix: TN={metrics.true_negatives:,}, "
                f"FP={metrics.false_positives:,}, "
                f"FN={metrics.false_negatives:,}, "
                f"TP={metrics.true_positives:,}")


def calculate_business_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    avg_transaction_amount: float = 100.0,
    fraud_cost_multiplier: float = 10.0,
    investigation_cost: float = 5.0
) -> Dict[str, float]:
    """
    Calculate business-oriented metrics.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        avg_transaction_amount: Average transaction amount
        fraud_cost_multiplier: Cost of fraud as multiple of transaction amount
        investigation_cost: Cost to investigate a flagged transaction
        
    Returns:
        Dictionary with business metrics
    """
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    
    # Costs
    missed_fraud_cost = fn * avg_transaction_amount * fraud_cost_multiplier
    investigation_cost_total = (tp + fp) * investigation_cost
    total_cost = missed_fraud_cost + investigation_cost_total
    
    # Baseline (no model - all fraud goes through)
    total_fraud = tp + fn
    baseline_cost = total_fraud * avg_transaction_amount * fraud_cost_multiplier
    
    # Savings
    savings = baseline_cost - total_cost
    savings_pct = (savings / baseline_cost * 100) if baseline_cost > 0 else 0
    
    return {
        "missed_fraud_cost": missed_fraud_cost,
        "investigation_cost": investigation_cost_total,
        "total_cost": total_cost,
        "baseline_cost": baseline_cost,
        "savings": savings,
        "savings_percentage": savings_pct
    }
