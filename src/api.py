"""
FastAPI service for fraud detection predictions.
"""

from typing import List, Optional
from pathlib import Path
import time

import numpy as np
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from loguru import logger

from src.config import api_config, model_config
from src.model import FraudDetector
from src.preprocessing import FraudPreprocessor


# Pydantic models for request/response
class TransactionFeatures(BaseModel):
    """Input features for a single transaction."""
    
    # V1-V28 are PCA-transformed features
    V1: float = Field(..., description="PCA component V1")
    V2: float = Field(..., description="PCA component V2")
    V3: float = Field(..., description="PCA component V3")
    V4: float = Field(..., description="PCA component V4")
    V5: float = Field(..., description="PCA component V5")
    V6: float = Field(..., description="PCA component V6")
    V7: float = Field(..., description="PCA component V7")
    V8: float = Field(..., description="PCA component V8")
    V9: float = Field(..., description="PCA component V9")
    V10: float = Field(..., description="PCA component V10")
    V11: float = Field(..., description="PCA component V11")
    V12: float = Field(..., description="PCA component V12")
    V13: float = Field(..., description="PCA component V13")
    V14: float = Field(..., description="PCA component V14")
    V15: float = Field(..., description="PCA component V15")
    V16: float = Field(..., description="PCA component V16")
    V17: float = Field(..., description="PCA component V17")
    V18: float = Field(..., description="PCA component V18")
    V19: float = Field(..., description="PCA component V19")
    V20: float = Field(..., description="PCA component V20")
    V21: float = Field(..., description="PCA component V21")
    V22: float = Field(..., description="PCA component V22")
    V23: float = Field(..., description="PCA component V23")
    V24: float = Field(..., description="PCA component V24")
    V25: float = Field(..., description="PCA component V25")
    V26: float = Field(..., description="PCA component V26")
    V27: float = Field(..., description="PCA component V27")
    V28: float = Field(..., description="PCA component V28")
    
    # Original features
    Time: float = Field(..., ge=0, description="Seconds elapsed since first transaction")
    Amount: float = Field(..., ge=0, description="Transaction amount")
    
    def to_array(self) -> np.ndarray:
        """Convert to numpy array in correct feature order."""
        return np.array([
            self.V1, self.V2, self.V3, self.V4, self.V5, self.V6, self.V7,
            self.V8, self.V9, self.V10, self.V11, self.V12, self.V13, self.V14,
            self.V15, self.V16, self.V17, self.V18, self.V19, self.V20, self.V21,
            self.V22, self.V23, self.V24, self.V25, self.V26, self.V27, self.V28,
            self.Time, self.Amount
        ])


class PredictionResponse(BaseModel):
    """Response for a single prediction."""
    
    is_fraud: bool = Field(..., description="Whether transaction is predicted as fraud")
    fraud_probability: float = Field(..., ge=0, le=1, description="Probability of fraud")
    risk_level: str = Field(..., description="Risk level: low, medium, high")
    inference_time_ms: float = Field(..., description="Inference time in milliseconds")


class BatchPredictionRequest(BaseModel):
    """Request for batch predictions."""
    
    transactions: List[TransactionFeatures] = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="List of transactions to evaluate"
    )


class BatchPredictionResponse(BaseModel):
    """Response for batch predictions."""
    
    predictions: List[PredictionResponse]
    total_transactions: int
    fraud_count: int
    total_inference_time_ms: float


class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str
    model_loaded: bool
    version: str


class ModelInfoResponse(BaseModel):
    """Model information response."""
    
    model_type: str
    parameters: dict
    threshold: float


# Initialize FastAPI app
app = FastAPI(
    title=api_config.title,
    description=api_config.description,
    version=api_config.version
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model and preprocessor
_model: Optional[FraudDetector] = None
_preprocessor: Optional[FraudPreprocessor] = None


def get_risk_level(probability: float) -> str:
    """Categorize fraud probability into risk levels."""
    if probability < 0.3:
        return "low"
    elif probability < 0.7:
        return "medium"
    else:
        return "high"


@app.on_event("startup")
async def load_model():
    """Load model on startup."""
    global _model, _preprocessor
    
    try:
        _model = FraudDetector.load(model_config.model_path)
        _preprocessor = FraudPreprocessor.load(model_config.preprocessor_path)
        logger.info("Model and preprocessor loaded successfully")
    except FileNotFoundError as e:
        logger.warning(f"Model files not found: {e}. API will return errors until model is trained.")
    except Exception as e:
        logger.error(f"Error loading model: {e}")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        model_loaded=_model is not None,
        version=api_config.version
    )


@app.get("/model/info", response_model=ModelInfoResponse)
async def model_info():
    """Get model information."""
    if _model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded. Please train the model first."
        )
    
    return ModelInfoResponse(
        model_type="LogisticRegression",
        parameters=_model.get_params(),
        threshold=api_config.fraud_threshold
    )


@app.post("/predict", response_model=PredictionResponse)
async def predict(transaction: TransactionFeatures):
    """
    Predict fraud for a single transaction.
    
    Returns:
        Prediction result with fraud probability and risk level
    """
    if _model is None or _preprocessor is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded. Please train the model first."
        )
    
    start_time = time.time()
    
    try:
        # Convert to array and reshape
        features = transaction.to_array().reshape(1, -1)
        
        # Preprocess (note: we need to handle the raw array format)
        import pandas as pd
        feature_names = [f"V{i}" for i in range(1, 29)] + ["Time", "Amount"]
        features_df = pd.DataFrame(features, columns=feature_names)
        features_processed = _preprocessor.transform(features_df)
        
        # Predict
        fraud_probability = _model.predict_fraud_probability(features_processed)[0]
        is_fraud = fraud_probability >= api_config.fraud_threshold
        
        inference_time_ms = (time.time() - start_time) * 1000
        
        return PredictionResponse(
            is_fraud=bool(is_fraud),
            fraud_probability=float(fraud_probability),
            risk_level=get_risk_level(fraud_probability),
            inference_time_ms=inference_time_ms
        )
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.post("/predict/batch", response_model=BatchPredictionResponse)
async def predict_batch(request: BatchPredictionRequest):
    """
    Predict fraud for multiple transactions.
    
    Returns:
        Batch prediction results
    """
    if _model is None or _preprocessor is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded. Please train the model first."
        )
    
    start_time = time.time()
    
    try:
        import pandas as pd
        
        # Convert all transactions to array
        features = np.array([t.to_array() for t in request.transactions])
        
        # Create DataFrame for preprocessing
        feature_names = [f"V{i}" for i in range(1, 29)] + ["Time", "Amount"]
        features_df = pd.DataFrame(features, columns=feature_names)
        features_processed = _preprocessor.transform(features_df)
        
        # Batch predict
        fraud_probabilities = _model.predict_fraud_probability(features_processed)
        
        total_inference_time_ms = (time.time() - start_time) * 1000
        per_transaction_time = total_inference_time_ms / len(request.transactions)
        
        # Build responses
        predictions = []
        fraud_count = 0
        
        for prob in fraud_probabilities:
            is_fraud = prob >= api_config.fraud_threshold
            if is_fraud:
                fraud_count += 1
            
            predictions.append(PredictionResponse(
                is_fraud=bool(is_fraud),
                fraud_probability=float(prob),
                risk_level=get_risk_level(prob),
                inference_time_ms=per_transaction_time
            ))
        
        return BatchPredictionResponse(
            predictions=predictions,
            total_transactions=len(request.transactions),
            fraud_count=fraud_count,
            total_inference_time_ms=total_inference_time_ms
        )
        
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch prediction failed: {str(e)}"
        )


@app.post("/model/reload")
async def reload_model():
    """Reload model from disk."""
    global _model, _preprocessor
    
    try:
        _model = FraudDetector.load(model_config.model_path)
        _preprocessor = FraudPreprocessor.load(model_config.preprocessor_path)
        logger.info("Model reloaded successfully")
        return {"status": "success", "message": "Model reloaded"}
    except Exception as e:
        logger.error(f"Error reloading model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reload model: {str(e)}"
        )


def run_server(host: str = api_config.host, port: int = api_config.port):
    """Run the API server."""
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()
