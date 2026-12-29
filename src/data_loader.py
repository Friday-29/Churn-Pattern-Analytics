"""Load and validate the CSV."""
import pandas as pd

NUMERIC = [
    "CustomerId", "CreditScore", "Age", "Tenure", "Balance", "NumOfProducts",
    "HasCrCard", "IsActiveMember", "EstimatedSalary", "Exited",
]
REQUIRED = NUMERIC + ["Geography", "Gender"]
BINARY = ["HasCrCard", "IsActiveMember", "Exited"]


def load_data(file) -> pd.DataFrame:
    df = pd.read_csv(file)
    df.columns = df.columns.str.strip()

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")

    if df.empty:
        raise ValueError("The file has no rows.")

    empty = [c for c in REQUIRED if df[c].isna().any()]
    if empty:
        raise ValueError(f"Blank values in: {', '.join(empty)}")

    text = [c for c in NUMERIC if not pd.api.types.is_numeric_dtype(df[c])]
    if text:
        raise ValueError(f"Non-numeric values in: {', '.join(text)}")

    for col in BINARY:
        if not df[col].isin([0, 1]).all():
            raise ValueError(f"{col} must contain only 0 and 1.")

    if (df["NumOfProducts"] < 1).any():
        raise ValueError("NumOfProducts must be at least 1.")

    if df["CustomerId"].duplicated().any():
        raise ValueError("CustomerId has duplicate values.")

    return df
