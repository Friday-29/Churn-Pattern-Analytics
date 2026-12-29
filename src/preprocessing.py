"""Clean the data and create customer segments."""
import numpy as np
import pandas as pd


def prepare_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop(columns=["Surname"], errors="ignore").copy()

    df["AgeGroup"] = pd.cut(
        df["Age"], bins=[0, 29, 45, 60, np.inf],
        labels=["<30", "30-45", "46-60", "60+"],
    )
    df["CreditBand"] = pd.cut(
        df["CreditScore"], bins=[0, 579, 699, np.inf],
        labels=["Low", "Medium", "High"],
    )
    df["TenureGroup"] = pd.cut(
        df["Tenure"], bins=[-1, 2, 6, np.inf],
        labels=["New", "Mid-term", "Long-term"],
    )

    median = df.loc[df["Balance"] > 0, "Balance"].median()
    df["BalanceSegment"] = np.select(
        [df["Balance"] == 0, df["Balance"] < median],
        ["Zero-balance", "Low-balance"],
        default="High-balance",
    )
    return df
