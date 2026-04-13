"""
Download the Telco Customer Churn dataset.

Source: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv

If the download fails, a synthetic version is generated locally.
"""

import os
import urllib.request
import pandas as pd
import numpy as np

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
URL = (
    "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/"
    "master/data/Telco-Customer-Churn.csv"
)
DEST = os.path.join(DATA_DIR, "telco_churn.csv")


def _generate_synthetic(n: int = 7000) -> pd.DataFrame:
    """Generate a synthetic churn dataset when the real one can't be fetched."""
    rng = np.random.default_rng(42)
    contracts = ["Month-to-month", "One year", "Two year"]
    internet = ["DSL", "Fiber optic", "No"]
    payment = [
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    ]

    df = pd.DataFrame(
        {
            "customerID": [f"C{i:05d}" for i in range(n)],
            "gender": rng.choice(["Male", "Female"], n),
            "SeniorCitizen": rng.choice([0, 1], n, p=[0.84, 0.16]),
            "Partner": rng.choice(["Yes", "No"], n),
            "Dependents": rng.choice(["Yes", "No"], n, p=[0.3, 0.7]),
            "tenure": rng.integers(0, 73, n),
            "PhoneService": rng.choice(["Yes", "No"], n, p=[0.9, 0.1]),
            "MultipleLines": rng.choice(
                ["Yes", "No", "No phone service"], n, p=[0.42, 0.48, 0.10]
            ),
            "InternetService": rng.choice(internet, n, p=[0.34, 0.44, 0.22]),
            "OnlineSecurity": rng.choice(
                ["Yes", "No", "No internet service"], n, p=[0.28, 0.50, 0.22]
            ),
            "OnlineBackup": rng.choice(
                ["Yes", "No", "No internet service"], n, p=[0.34, 0.44, 0.22]
            ),
            "DeviceProtection": rng.choice(
                ["Yes", "No", "No internet service"], n, p=[0.34, 0.44, 0.22]
            ),
            "TechSupport": rng.choice(
                ["Yes", "No", "No internet service"], n, p=[0.29, 0.49, 0.22]
            ),
            "StreamingTV": rng.choice(
                ["Yes", "No", "No internet service"], n, p=[0.38, 0.40, 0.22]
            ),
            "StreamingMovies": rng.choice(
                ["Yes", "No", "No internet service"], n, p=[0.39, 0.39, 0.22]
            ),
            "Contract": rng.choice(contracts, n, p=[0.55, 0.21, 0.24]),
            "PaperlessBilling": rng.choice(["Yes", "No"], n, p=[0.59, 0.41]),
            "PaymentMethod": rng.choice(payment, n),
            "MonthlyCharges": np.round(rng.uniform(18, 120, n), 2),
            "TotalCharges": None,  # filled below
        }
    )
    df["TotalCharges"] = np.round(
        df["tenure"] * df["MonthlyCharges"]
        + rng.normal(0, 50, n).clip(-100, 500),
        2,
    )
    df.loc[df["TotalCharges"] < 0, "TotalCharges"] = 0

    # Simulate churn: higher probability for month-to-month, low tenure, high charges
    churn_prob = (
        0.15
        + 0.30 * (df["Contract"] == "Month-to-month").astype(float)
        - 0.005 * df["tenure"]
        + 0.002 * df["MonthlyCharges"]
    ).clip(0.05, 0.95)
    df["Churn"] = (rng.random(n) < churn_prob).map({True: "Yes", False: "No"})

    # Inject a few missing TotalCharges (like the real dataset)
    missing_idx = rng.choice(n, size=11, replace=False)
    df.loc[missing_idx, "TotalCharges"] = " "

    return df


def download() -> str:
    """Download dataset; fall back to synthetic generation."""
    os.makedirs(DATA_DIR, exist_ok=True)

    if os.path.exists(DEST):
        print(f"Dataset already exists at {DEST}")
        return DEST

    try:
        print(f"Downloading from {URL} ...")
        urllib.request.urlretrieve(URL, DEST)
        print(f"Saved to {DEST}")
    except Exception as exc:
        print(f"Download failed ({exc}). Generating synthetic dataset ...")
        df = _generate_synthetic()
        df.to_csv(DEST, index=False)
        print(f"Synthetic dataset saved to {DEST}")

    return DEST


if __name__ == "__main__":
    download()
