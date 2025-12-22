# Online Payment Fraud Detection

A production-ready machine learning system for detecting fraudulent credit card transactions using Logistic Regression.

## Features

- **Logistic Regression** classifier with interpretable feature importance
- **Class imbalance handling** via:
  - Balanced class weights (default)
  - SMOTE oversampling (optional)
- **Production-ready code** with:
  - Modular architecture
  - Comprehensive logging
  - Type hints throughout
  - Unit tests
- **FastAPI REST service** for real-time predictions
- **Configurable thresholds** for precision/recall tradeoff

## Project Structure

```
fraud-detection/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration settings
│   ├── data_loader.py     # Data loading utilities
│   ├── preprocessing.py   # Feature preprocessing
│   ├── model.py           # Fraud detector model
│   ├── evaluation.py      # Evaluation metrics
│   └── api.py             # FastAPI service
├── scripts/
│   ├── train.py           # Training script
│   └── download_data.py   # Dataset download helper
├── tests/
│   ├── test_model.py      # Model tests
│   └── test_api.py        # API tests
├── data/                  # Data directory (gitignored)
├── models/                # Saved models (gitignored)
├── requirements.txt
└── README.md
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get the Data

**Option A: Download from Kaggle** (requires Kaggle API credentials)
```bash
python scripts/download_data.py
```

**Option B: Manual download**
1. Go to [Kaggle Credit Card Fraud Dataset](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)
2. Download `creditcard.csv`
3. Place it in the `data/` directory

**Option C: Use synthetic data** (for testing)
```bash
python scripts/train.py --use-synthetic
```

### 3. Train the Model

```bash
# Train with default settings (balanced class weights)
python scripts/train.py

# Train with SMOTE oversampling
python scripts/train.py --use-smote

# Train with synthetic data (no real data needed)
python scripts/train.py --use-synthetic --n-samples 50000

# Find optimal threshold
python scripts/train.py --optimize-threshold
```

### 4. Run the API

```bash
# Start the FastAPI server
uvicorn src.api:app --host 0.0.0.0 --port 8000

# Or use the built-in runner
python -m src.api
```

### 5. Make Predictions

```bash
# Health check
curl http://localhost:8000/health

# Single prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "V1": -1.359807, "V2": -0.072781, "V3": 2.536347, "V4": 1.378155,
    "V5": -0.338321, "V6": 0.462388, "V7": 0.239599, "V8": 0.098698,
    "V9": 0.363787, "V10": 0.090794, "V11": -0.551600, "V12": -0.617801,
    "V13": -0.991390, "V14": -0.311169, "V15": 1.468177, "V16": -0.470401,
    "V17": 0.207971, "V18": 0.025791, "V19": 0.403993, "V20": 0.251412,
    "V21": -0.018307, "V22": 0.277838, "V23": -0.110474, "V24": 0.066928,
    "V25": 0.128539, "V26": -0.189115, "V27": 0.133558, "V28": -0.021053,
    "Time": 0.0, "Amount": 149.62
  }'
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/model/info` | GET | Model information |
| `/predict` | POST | Single transaction prediction |
| `/predict/batch` | POST | Batch predictions (up to 1000) |
| `/model/reload` | POST | Reload model from disk |

## Handling Class Imbalance

The credit card fraud dataset is highly imbalanced (~0.17% fraud). We provide two strategies:

### 1. Balanced Class Weights (Default)

Automatically adjusts weights inversely proportional to class frequencies:
- Penalizes misclassification of fraud more heavily
- No data augmentation needed
- Works well in most cases

```bash
python scripts/train.py  # Uses class weights by default
```

### 2. SMOTE Oversampling

Generates synthetic fraud samples to balance the dataset:
- Creates new samples by interpolating between existing fraud cases
- Can improve recall but may introduce noise
- More computationally expensive

```bash
python scripts/train.py --use-smote
```

## Model Performance

Example metrics on the Kaggle credit card fraud dataset:

| Metric | Value |
|--------|-------|
| Accuracy | 0.9993 |
| Precision | 0.87 |
| Recall | 0.62 |
| F1 Score | 0.72 |
| ROC-AUC | 0.97 |
| PR-AUC | 0.75 |

**Note:** Accuracy is misleading for imbalanced datasets. Focus on Precision, Recall, and PR-AUC.

## Configuration

Edit `src/config.py` to customize:

```python
# Model parameters
C = 1.0              # Regularization (inverse)
max_iter = 1000      # Max solver iterations
test_size = 0.2      # Train/test split ratio

# Class imbalance
use_class_weight = True   # Use balanced weights
use_smote = False         # Use SMOTE oversampling

# API settings
fraud_threshold = 0.5     # Classification threshold
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src
```

## Tech Stack

- **Python 3.9+**
- **Scikit-learn** - Machine learning
- **Imbalanced-learn** - SMOTE implementation
- **Pandas/NumPy** - Data processing
- **FastAPI** - REST API
- **Uvicorn** - ASGI server
- **Pytest** - Testing
- **Loguru** - Logging

## Dataset

This project uses the [Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) dataset from Kaggle:

- 284,807 transactions (492 fraudulent, 0.172%)
- 28 PCA-transformed features (V1-V28)
- 2 original features: Time and Amount
- Binary target: 0 (legitimate) or 1 (fraud)

## License

MIT License
