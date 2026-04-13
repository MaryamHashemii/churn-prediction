# Telecom Customer Churn Prediction

End-to-end ML system that predicts customer churn for a telecom provider — data analysis, model training, REST API, and Android client.

---

## Problem

Churn (voluntary cancellation) is expensive. Acquiring a new customer costs 5–25× more than retaining one. Most providers only notice churn after the customer is gone, when win-back rates are low.

A model that flags at-risk accounts before cancellation gives retention teams time to act — discounts, plan changes, or proactive support.

---

## Dataset

**IBM Telco Customer Churn** — 7,043 customers, 21 raw features, binary target.

| Feature | Type | Description |
|---------|------|-------------|
| `tenure` | Numeric | Months the customer has been active |
| `MonthlyCharges` | Numeric | Current monthly bill (USD) |
| `TotalCharges` | Numeric | Cumulative amount billed |
| `Contract` | Categorical | Month-to-month · One year · Two year |
| `InternetService` | Categorical | DSL · Fiber optic · None |
| `PaymentMethod` | Categorical | Electronic check · Mailed check · Bank transfer · Credit card |
| `Churn` | Binary | **Target** — Yes (26.5%) / No (73.5%) |

Other features: demographics (`gender`, `SeniorCitizen`, `Partner`, `Dependents`) and service subscriptions (`PhoneService`, `OnlineSecurity`, `TechSupport`, `StreamingTV`, etc.).

Source: [IBM Telco Dataset](https://github.com/IBM/telco-customer-churn-on-icp4d)

---

## Approach

### 1. Exploratory Data Analysis
- Class distribution: 26.5% churn (imbalanced)
- Churn rate breakdowns by contract type, internet service, tenure cohort, payment method
- Correlations between tenure, charges, and churn

### 2. Data Preprocessing
- Converted `TotalCharges` whitespace strings to NaN; imputed with `tenure × MonthlyCharges`
- Dropped `customerID` (non-predictive identifier)
- Label-encoded all categorical features
- Standardized numeric features with `StandardScaler`

### 3. Feature Engineering
Three derived features:

| Feature | Logic |
|---------|-------|
| `AvgChargePerMonth` | `TotalCharges / tenure` |
| `TenureGroup` | Binned into 0–12, 13–24, 25–48, 49–60, 61–72 |
| `NumServices` | Count of "Yes" across 9 service columns |

### 4. Model Training
Three classifiers trained on an 80/20 stratified split:

| Model | Configuration |
|-------|--------------|
| Logistic Regression | `class_weight="balanced"`, `max_iter=1000` |
| Random Forest | 200 trees, `max_depth=10`, `class_weight="balanced"` |
| XGBoost | 200 rounds, `max_depth=6`, `lr=0.1`, `scale_pos_weight` adjusted |

All models use class weighting to handle the imbalanced target.

### 5. Serving
- `ChurnPredictor` class wraps model + scaler + encoders for inference
- FastAPI exposes `POST /predict-churn`
- Android app (Compose, MVVM + Clean Architecture, Hilt) consumes the API

---

## Results

Metrics computed on the held-out 20% test set (1,409 samples, stratified).

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|-------|----------|-----------|--------|-----|---------|
| **Logistic Regression** | **0.737** | **0.503** | **0.797** | **0.617** | **0.840** |
| Random Forest | 0.765 | 0.546 | 0.684 | 0.607 | 0.838 |
| XGBoost | 0.758 | 0.534 | 0.695 | 0.604 | 0.831 |

**Selected model: Logistic Regression** (highest ROC-AUC: 0.840).

Logistic Regression has the best recall (0.797) — it catches ~80% of actual churners. Lower precision (0.503) means some false alarms, but for churn the cost of missing a real churner far outweighs the cost of an unnecessary retention offer.

---

## Business Insights

| # | Finding | Recommended Action |
|---|---------|-------------------|
| 1 | Month-to-month customers churn at **3× the rate** of annual/biennial contracts | Offer contract upgrade incentives (e.g., 15% discount for locking in 1 year) |
| 2 | Customers with tenure < 12 months and charges > $70/mo are the highest-risk segment | Trigger onboarding check-ins and early loyalty discounts |
| 3 | Fiber optic subscribers churn more than DSL, despite higher ARPU | Audit fiber service quality and competitive pricing |
| 4 | Electronic check payers churn at nearly 2× the rate of auto-pay users | Incentivize migration to automatic payment methods |
| 5 | Each additional subscribed service reduces churn probability | Promote bundled packages; cross-sell underutilized services |
| 6 | Customers without tech support or online security churn more | Offer free trials of add-on security/support services |

---

## Limitations

- Trained on a single snapshot — no retraining pipeline, so the model will degrade over time (concept drift)
- No temporal features (usage trends, support tickets, billing disputes)
- Label encoding multi-class categoricals introduces ordinal assumptions; one-hot or target encoding may work better
- No cost-sensitive loss function — false negatives and false positives are weighted equally
- Results are specific to this IBM Telco dataset
- API has no auth — production would need API keys, rate limiting, HTTPS

---

## Project Structure

```
churn-prediction/
├── data/                      # Dataset
│   └── telco_churn.csv
├── notebooks/
│   └── 01_eda.ipynb           # Exploratory data analysis
├── src/
│   ├── download_data.py       # Dataset downloader
│   ├── preprocessing.py       # Cleaning, encoding, scaling, feature engineering
│   ├── train.py               # Model training, evaluation, selection
│   └── predict.py             # Inference wrapper (ChurnPredictor)
├── models/                    # Saved artifacts
│   ├── best_model.joblib      # Trained model
│   ├── scaler.joblib           # Fitted StandardScaler
│   ├── label_encoders.joblib   # Fitted LabelEncoders
│   ├── feature_names.joblib    # Feature order
│   └── metadata.json           # Model metadata
├── api/
│   └── main.py                # FastAPI REST API
├── android/                   # Native Android client
│   └── app/src/main/java/com/churn/prediction/
│       ├── data/              # Data layer (API, DTOs, repository impl, DI)
│       ├── domain/            # Domain layer (models, repository interface, use cases)
│       └── presentation/      # Presentation layer (ViewModel, Compose UI, theme)
└── requirements.txt
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download dataset
python src/download_data.py

# 3. Train models (outputs metrics, saves best model to models/)
cd src && python train.py && cd ..

# 4. Start the API
uvicorn api.main:app --host 0.0.0.0 --port 8000

# 5. Test a prediction
curl -X POST http://localhost:8000/predict-churn \
  -H "Content-Type: application/json" \
  -d '{"tenure": 2, "MonthlyCharges": 89.5, "Contract": "Month-to-month"}'
```

For the Android client, open `android/` in Android Studio, sync Gradle, and run on an emulator. The app connects to `http://10.0.2.2:8000/` (emulator alias for host localhost).
