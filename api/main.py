"""
FastAPI application — Churn Prediction API.
"""

import sys
import os

# Allow imports from src/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from predict import ChurnPredictor

app = FastAPI(
    title="Churn Prediction API",
    description="Predict whether a customer will churn based on account and usage features.",
    version="1.0.0",
)

# Load model once at startup
predictor = ChurnPredictor()


class ChurnRequest(BaseModel):
    """Input schema for churn prediction."""

    tenure: Optional[int] = Field(None, ge=0, le=72, description="Months as customer")
    monthly_charges: Optional[float] = Field(None, ge=0, alias="MonthlyCharges")
    total_charges: Optional[float] = Field(None, ge=0, alias="TotalCharges")
    contract: Optional[str] = Field(
        None,
        alias="Contract",
        description="Month-to-month | One year | Two year",
    )
    internet_service: Optional[str] = Field(None, alias="InternetService")
    payment_method: Optional[str] = Field(None, alias="PaymentMethod")
    gender: Optional[str] = None
    senior_citizen: Optional[int] = Field(None, ge=0, le=1, alias="SeniorCitizen")
    partner: Optional[str] = Field(None, alias="Partner")
    dependents: Optional[str] = Field(None, alias="Dependents")
    phone_service: Optional[str] = Field(None, alias="PhoneService")
    online_security: Optional[str] = Field(None, alias="OnlineSecurity")
    tech_support: Optional[str] = Field(None, alias="TechSupport")
    streaming_tv: Optional[str] = Field(None, alias="StreamingTV")
    paperless_billing: Optional[str] = Field(None, alias="PaperlessBilling")

    model_config = {"populate_by_name": True}


class ChurnResponse(BaseModel):
    """Output schema for churn prediction."""

    churn: bool
    probability: float = Field(..., ge=0, le=1)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict-churn", response_model=ChurnResponse)
def predict_churn(req: ChurnRequest):
    """Predict churn for a single customer."""
    # Build input dict, keeping only provided fields
    input_data = {}
    field_map = {
        "tenure": "tenure",
        "monthly_charges": "MonthlyCharges",
        "total_charges": "TotalCharges",
        "contract": "Contract",
        "internet_service": "InternetService",
        "payment_method": "PaymentMethod",
        "gender": "gender",
        "senior_citizen": "SeniorCitizen",
        "partner": "Partner",
        "dependents": "Dependents",
        "phone_service": "PhoneService",
        "online_security": "OnlineSecurity",
        "tech_support": "TechSupport",
        "streaming_tv": "StreamingTV",
        "paperless_billing": "PaperlessBilling",
    }

    for field_name, data_key in field_map.items():
        val = getattr(req, field_name)
        if val is not None:
            input_data[data_key] = val

    try:
        result = predictor.predict(input_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return ChurnResponse(churn=result["churn"], probability=result["probability"])
