import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    roc_auc_score
)

df = pd.read_parquet(
    "data/dashboard/customer_segments.parquet"
)

features = [
    "total_revenue",
    "avg_transaction_value",
    "transaction_count",
    "total_quantity",
    "customer_lifetime_days"
]

X = df[features]

y = df["churned"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    random_state=42
)

model.fit(X_train, y_train)

pred = model.predict(X_test)

prob = model.predict_proba(X_test)[:,1]

print("Accuracy:", accuracy_score(y_test, pred))
print("F1:", f1_score(y_test, pred))
print("ROC AUC:", roc_auc_score(y_test, prob))

joblib.dump(
    model,
    "models/churn_rf.pkl"
)

print("Model saved")