"""
Data preprocessing pipeline for the Telco Customer Churn dataset.

Handles:
- Missing value imputation
- Categorical encoding (label + one-hot)
- Feature scaling
- Train/test splitting
"""

import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "telco_churn.csv")
MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")


def load_raw_data(path: str = DATA_PATH) -> pd.DataFrame:
    """Load the raw CSV dataset."""
    df = pd.read_csv(path)
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Handle missing values and type corrections."""
    df = df.copy()

    # TotalCharges has whitespace strings for missing values
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    # Impute missing TotalCharges with tenure * MonthlyCharges
    mask = df["TotalCharges"].isna()
    df.loc[mask, "TotalCharges"] = df.loc[mask, "tenure"] * df.loc[mask, "MonthlyCharges"]

    # Drop customerID — not a feature
    if "customerID" in df.columns:
        df.drop(columns=["customerID"], inplace=True)

    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create new features from existing columns."""
    df = df.copy()

    # Average monthly charge over tenure
    df["AvgChargePerMonth"] = np.where(
        df["tenure"] > 0,
        df["TotalCharges"] / df["tenure"],
        df["MonthlyCharges"],
    )

    # Tenure group
    df["TenureGroup"] = pd.cut(
        df["tenure"],
        bins=[0, 12, 24, 48, 60, 72],
        labels=["0-12", "13-24", "25-48", "49-60", "61-72"],
        include_lowest=True,
    )

    # Number of services subscribed
    service_cols = [
        "PhoneService", "MultipleLines", "InternetService",
        "OnlineSecurity", "OnlineBackup", "DeviceProtection",
        "TechSupport", "StreamingTV", "StreamingMovies",
    ]
    existing_service_cols = [c for c in service_cols if c in df.columns]
    df["NumServices"] = df[existing_service_cols].apply(
        lambda row: sum(1 for v in row if v == "Yes"), axis=1
    )

    return df


def encode_and_scale(
    df: pd.DataFrame, fit: bool = True, scaler=None, label_encoders=None
):
    """
    Encode categorical columns and scale numerical ones.

    Parameters
    ----------
    df : DataFrame
    fit : bool
        If True, fit new encoders/scaler. If False, use provided ones.
    scaler : StandardScaler or None
    label_encoders : dict or None

    Returns
    -------
    X : np.ndarray
    y : np.ndarray
    scaler : fitted StandardScaler
    label_encoders : dict of fitted LabelEncoders
    feature_names : list[str]
    """
    df = df.copy()

    # Encode target
    df["Churn"] = df["Churn"].map({"Yes": 1, "No": 0})
    y = df["Churn"].values
    df.drop(columns=["Churn"], inplace=True)

    # Identify column types
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    num_cols = df.select_dtypes(include=["number"]).columns.tolist()

    # Label-encode categorical columns
    if fit:
        label_encoders = {}
    for col in cat_cols:
        if fit:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            label_encoders[col] = le
        else:
            le = label_encoders[col]
            # Handle unseen labels gracefully
            known = set(le.classes_)
            df[col] = df[col].astype(str).apply(
                lambda x, _le=le, _known=known: (
                    _le.transform([x])[0] if x in _known else -1
                )
            )

    feature_names = df.columns.tolist()

    # Scale
    if fit:
        scaler = StandardScaler()
        X = scaler.fit_transform(df.values)
    else:
        X = scaler.transform(df.values)

    return X, y, scaler, label_encoders, feature_names


def preprocess_pipeline(
    test_size: float = 0.2, random_state: int = 42
):
    """
    Full preprocessing pipeline: load → clean → engineer → encode → split.

    Returns
    -------
    X_train, X_test, y_train, y_test, scaler, label_encoders, feature_names
    """
    df = load_raw_data()
    df = clean_data(df)
    df = engineer_features(df)

    X, y, scaler, label_encoders, feature_names = encode_and_scale(df, fit=True)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    # Persist artifacts
    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(scaler, os.path.join(MODELS_DIR, "scaler.joblib"))
    joblib.dump(label_encoders, os.path.join(MODELS_DIR, "label_encoders.joblib"))
    joblib.dump(feature_names, os.path.join(MODELS_DIR, "feature_names.joblib"))

    print(f"Preprocessing complete. Train: {X_train.shape}, Test: {X_test.shape}")
    print(f"Churn rate — train: {y_train.mean():.2%}, test: {y_test.mean():.2%}")

    return X_train, X_test, y_train, y_test, scaler, label_encoders, feature_names


if __name__ == "__main__":
    preprocess_pipeline()
