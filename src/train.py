"""
Model training for churn prediction.

Trains multiple classifiers and evaluates them:
- Logistic Regression (baseline)
- Random Forest
- XGBoost

Saves the best model and prints comprehensive evaluation metrics.
"""

import os
import json
import numpy as np
import pandas as pd
import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
)
from xgboost import XGBClassifier

from preprocessing import preprocess_pipeline

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")


def _evaluate(name: str, model, X_test, y_test) -> dict:
    """Evaluate a model and return metrics dict."""
    y_pred = model.predict(X_test)
    y_prob = (
        model.predict_proba(X_test)[:, 1]
        if hasattr(model, "predict_proba")
        else y_pred.astype(float)
    )

    metrics = {
        "model": name,
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred),
        "recall": recall_score(y_test, y_pred),
        "f1": f1_score(y_test, y_pred),
        "roc_auc": roc_auc_score(y_test, y_prob),
    }

    print(f"\n{'='*50}")
    print(f"  {name}")
    print(f"{'='*50}")
    print(classification_report(y_test, y_pred, target_names=["No Churn", "Churn"]))
    print(f"ROC-AUC: {metrics['roc_auc']:.4f}")

    # Confusion matrix plot
    cm = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
                xticklabels=["No Churn", "Churn"],
                yticklabels=["No Churn", "Churn"])
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(f"{name} — Confusion Matrix")
    plt.tight_layout()
    fig.savefig(os.path.join(MODELS_DIR, f"cm_{name.lower().replace(' ', '_')}.png"), dpi=120)
    plt.close(fig)

    return metrics


def _plot_feature_importance(model, feature_names: list[str], name: str):
    """Plot feature importance for tree-based models."""
    if not hasattr(model, "feature_importances_"):
        return
    importances = model.feature_importances_
    idx = np.argsort(importances)[-15:]  # top 15

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(range(len(idx)), importances[idx], color="steelblue")
    ax.set_yticks(range(len(idx)))
    ax.set_yticklabels([feature_names[i] for i in idx])
    ax.set_title(f"{name} — Top Feature Importances")
    ax.set_xlabel("Importance")
    plt.tight_layout()
    fig.savefig(os.path.join(MODELS_DIR, f"fi_{name.lower().replace(' ', '_')}.png"), dpi=120)
    plt.close(fig)


def train():
    """Train, evaluate, and save the best model."""
    # 1. Preprocess
    X_train, X_test, y_train, y_test, scaler, label_encoders, feature_names = (
        preprocess_pipeline()
    )

    os.makedirs(MODELS_DIR, exist_ok=True)

    # 2. Define models
    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=42
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, max_depth=10, class_weight="balanced",
            random_state=42, n_jobs=-1
        ),
        "XGBoost": XGBClassifier(
            n_estimators=200, max_depth=6, learning_rate=0.1,
            scale_pos_weight=(y_train == 0).sum() / (y_train == 1).sum(),
            eval_metric="logloss", random_state=42, n_jobs=-1,
        ),
    }

    # 3. Train & evaluate
    all_metrics = []
    best_auc = -1
    best_name = None
    best_model = None

    for name, model in models.items():
        model.fit(X_train, y_train)
        metrics = _evaluate(name, model, X_test, y_test)
        all_metrics.append(metrics)
        _plot_feature_importance(model, feature_names, name)

        if metrics["roc_auc"] > best_auc:
            best_auc = metrics["roc_auc"]
            best_name = name
            best_model = model

    # 4. Save best model
    joblib.dump(best_model, os.path.join(MODELS_DIR, "best_model.joblib"))

    # Save metrics comparison
    metrics_df = pd.DataFrame(all_metrics)
    metrics_df.to_csv(os.path.join(MODELS_DIR, "metrics_comparison.csv"), index=False)

    # Save model metadata
    metadata = {
        "best_model": best_name,
        "roc_auc": best_auc,
        "feature_names": feature_names,
    }
    with open(os.path.join(MODELS_DIR, "metadata.json"), "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\n{'='*50}")
    print(f"  Best model: {best_name} (ROC-AUC = {best_auc:.4f})")
    print(f"  Saved to models/best_model.joblib")
    print(f"{'='*50}")

    # 5. Precision vs Recall discussion
    print("\n📊 Precision vs Recall — Why it matters for churn:")
    print("-" * 50)
    print("• High RECALL = catch most churners (fewer false negatives)")
    print("  → Important when the cost of losing a customer is high")
    print("  → A missed churner = lost revenue")
    print("• High PRECISION = fewer false alarms (fewer false positives)")
    print("  → Important when retention campaigns are expensive")
    print("  → A false alarm = wasted retention budget")
    print("• For churn: RECALL is usually more important because")
    print("  losing a customer costs more than a retention offer.")
    print("-" * 50)

    return best_model, metrics_df


if __name__ == "__main__":
    train()
