"""
Prediction module — loads the trained model and makes churn predictions.

Used both as a standalone script and imported by the FastAPI app.
"""

import os
import numpy as np
import pandas as pd
import joblib

from preprocessing import load_raw_data, clean_data, engineer_features

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")


class ChurnPredictor:
    """Wraps the trained model, scaler, and encoders for inference."""

    def __init__(self, models_dir: str = MODELS_DIR):
        self.model = joblib.load(os.path.join(models_dir, "best_model.joblib"))
        self.scaler = joblib.load(os.path.join(models_dir, "scaler.joblib"))
        self.label_encoders = joblib.load(os.path.join(models_dir, "label_encoders.joblib"))
        self.feature_names = joblib.load(os.path.join(models_dir, "feature_names.joblib"))

    def _build_dataframe(self, input_data: dict) -> pd.DataFrame:
        """
        Build a single-row DataFrame from user input, filling defaults
        for missing columns so the feature vector matches training.
        """
        # Load a sample row to get all column defaults
        sample = load_raw_data().iloc[:1].copy()
        sample = clean_data(sample)
        sample = engineer_features(sample)

        # Drop target if present
        if "Churn" in sample.columns:
            sample.drop(columns=["Churn"], inplace=True)

        # Overwrite with user-supplied values
        for key, val in input_data.items():
            if key in sample.columns:
                sample.at[sample.index[0], key] = val

        # Recompute engineered features that depend on inputs
        if "tenure" in input_data or "TotalCharges" in input_data or "MonthlyCharges" in input_data:
            tenure = sample["tenure"].iloc[0]
            monthly = sample["MonthlyCharges"].iloc[0]
            sample["AvgChargePerMonth"] = monthly if tenure == 0 else sample["TotalCharges"].iloc[0] / tenure
            sample["TenureGroup"] = pd.cut(
                [tenure], bins=[0, 12, 24, 48, 60, 72],
                labels=["0-12", "13-24", "25-48", "49-60", "61-72"],
                include_lowest=True,
            )[0]

        return sample

    def predict(self, input_data: dict) -> dict:
        """
        Predict churn for a single user.

        Parameters
        ----------
        input_data : dict
            Keys can include: tenure, MonthlyCharges, TotalCharges, Contract,
            InternetService, PaymentMethod, gender, SeniorCitizen, etc.

        Returns
        -------
        dict with keys: churn (bool), probability (float)
        """
        df = self._build_dataframe(input_data)

        # Encode categoricals using saved encoders
        cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
        for col in cat_cols:
            le = self.label_encoders[col]
            known = set(le.classes_)
            df[col] = df[col].astype(str).apply(
                lambda x, _le=le, _known=known: (
                    _le.transform([x])[0] if x in _known else -1
                )
            )

        # Ensure column order matches training
        df = df[self.feature_names]

        X = self.scaler.transform(df.values)

        prob = self.model.predict_proba(X)[0, 1]
        churn = bool(prob >= 0.5)

        return {"churn": churn, "probability": round(float(prob), 4)}


if __name__ == "__main__":
    predictor = ChurnPredictor()

    # Example prediction
    sample = {
        "tenure": 12,
        "MonthlyCharges": 70.0,
        "Contract": "Month-to-month",
        "InternetService": "Fiber optic",
        "PaymentMethod": "Electronic check",
    }
    result = predictor.predict(sample)
    print(f"\nInput:  {sample}")
    print(f"Output: {result}")
