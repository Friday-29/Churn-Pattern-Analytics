"""KPI calculations."""
import pandas as pd


def rate(df: pd.DataFrame) -> float:
    return float(df["Exited"].mean()) if len(df) else 0.0


def segment_table(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Customers, churn rate and share of customers and churn for each segment."""
    table = (
        df.groupby(column, observed=True)["Exited"]
        .agg(Customers="count", Churned="sum", ChurnRate="mean")
        .reset_index()
    )
    table["ChurnRate"] *= 100
    table["ShareOfCustomers"] = table["Customers"] / table["Customers"].sum() * 100
    table["ShareOfChurn"] = table["Churned"] / max(table["Churned"].sum(), 1) * 100
    return table


def engagement_drop(df: pd.DataFrame):
    active = rate(df[df["IsActiveMember"] == 1])
    inactive = rate(df[df["IsActiveMember"] == 0])
    return inactive / active if active else None


def risk_table(df: pd.DataFrame, base_rate: float) -> pd.DataFrame:
    table = segment_table(df, "Geography")
    table["RiskIndex"] = table["ChurnRate"] / (base_rate * 100) if base_rate else 0.0
    lost = df[df["Exited"] == 1].groupby("Geography")["Balance"].sum()
    table["BalanceLost"] = table["Geography"].map(lost).fillna(0)
    return table