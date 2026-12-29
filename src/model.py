"""Churn prediction model."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CATEGORICAL = ["Geography", "Gender"]
NUMERIC = [
    "CreditScore", "Age", "Tenure", "Balance", "NumOfProducts",
    "HasCrCard", "IsActiveMember", "EstimatedSalary",
]
FEATURES = CATEGORICAL + NUMERIC


def train_model(df: pd.DataFrame):
    X_train, X_test, y_train, y_test = train_test_split(
        df[FEATURES], df["Exited"], test_size=0.2,
        stratify=df["Exited"], random_state=42,
    )
    encode = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", StandardScaler(), NUMERIC),
    ])
    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=5,
            class_weight="balanced", random_state=42,
        ),
    }
    pipes = {
        name: Pipeline([("encode", encode), ("model", m)])
        for name, m in candidates.items()
    }
    cv = {
        name: cross_val_score(p, X_train, y_train, cv=5, scoring="roc_auc").mean()
        for name, p in pipes.items()
    }
    best = max(cv, key=cv.get)
    model = pipes[best].fit(X_train, y_train)

    predicted = model.predict(X_test)
    scores = {
        "Accuracy": accuracy_score(y_test, predicted),
        "Precision": precision_score(y_test, predicted, zero_division=0),
        "Recall": recall_score(y_test, predicted),
        "F1": f1_score(y_test, predicted),
        "ROC AUC": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
    }

    estimator = model.named_steps["model"]
    weights = getattr(estimator, "feature_importances_", None)
    if weights is None:
        weights = abs(estimator.coef_[0])
    names = model.named_steps["encode"].get_feature_names_out()
    importance = pd.DataFrame({
        "Feature": [n.split("__")[1] for n in names],
        "Importance": weights,
    }).sort_values("Importance")

    return model, best, scores, importance