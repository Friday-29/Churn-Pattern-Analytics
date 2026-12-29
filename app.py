import time
from io import BytesIO
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from cryptography.fernet import Fernet, InvalidToken

from src import charts, kpis, visuals
from src.data_loader import load_data
from src.model import FEATURES, train_model
from src.preprocessing import prepare_data
from src.style import apply_style

ROOT = Path(__file__).parent
FILTERS = {
    "Geography": "Geography", "Gender": "Gender", "Age group": "AgeGroup",
    "Credit band": "CreditBand", "Tenure group": "TenureGroup",
    "Balance segment": "BalanceSegment",
}

st.set_page_config(page_title="European Bank Churn", page_icon="🏦", layout="wide")
apply_style()
visuals.animate_charts()


@st.cache_data
def get_data():
    source = next((ROOT / "data").glob("*.csv"), None)
    if source is None:
        token = (ROOT / "data.enc").read_bytes()
        source = BytesIO(Fernet(st.secrets["DATA_KEY"]).decrypt(token))
    return prepare_data(load_data(source))


@st.cache_resource
def get_model(data):
    return train_model(data)


def reset_filters():
    for key in list(st.session_state):
        if key.startswith("f_"):
            del st.session_state[key]


def show_table(table):
    progress = st.column_config.ProgressColumn
    number = st.column_config.NumberColumn
    st.dataframe(table, hide_index=True, column_config={
        "ChurnRate": progress("Churn rate", min_value=0, max_value=100, format="%.1f%%"),
        "ShareOfChurn": progress("Share of churn", min_value=0, max_value=100, format="%.1f%%"),
        "ShareOfCustomers": number("Share of customers", format="%.1f%%"),
        "RiskIndex": number("Risk index", format="%.2f"),
        "BalanceLost": number("Balance lost", format="%.0f"),
    })


try:
    full = get_data()
except (FileNotFoundError, KeyError):
    st.error("No data found. Add a CSV to data/, or set up data.enc and DATA_KEY.")
    st.stop()
except InvalidToken:
    st.error("DATA_KEY does not match data.enc.")
    st.stop()
except ValueError as error:
    st.error(str(error))
    st.stop()

with st.sidebar:
    st.header("Filters")
    df = full
    for label, column in FILTERS.items():
        values = full[column]
        if isinstance(values.dtype, pd.CategoricalDtype):
            options = [str(v) for v in values.cat.categories]
        else:
            options = sorted(values.astype(str).unique())
        picked = st.pills(label, options, selection_mode="multi", key=f"f_{column}")
        if picked:
            df = df[df[column].astype(str).isin(picked)]
    activity = st.segmented_control(
        "Activity", ["All", "Active", "Inactive"], default="All", key="f_activity"
    )
    if activity in ("Active", "Inactive"):
        df = df[df["IsActiveMember"] == int(activity == "Active")]
    share = st.slider("High-value: top % by balance", 5, 50, 25, step=5, key="f_top")
    st.button("Reset filters", on_click=reset_filters,
              icon=":material/restart_alt:", width="stretch")

if df.empty:
    st.warning("No customers match these filters.")
    st.stop()

base = kpis.rate(full)
drop = kpis.engagement_drop(df)
risk = kpis.risk_table(df, base)
worst = risk.loc[risk["RiskIndex"].idxmax()]
cutoff = full["Balance"].quantile(1 - share / 100)
premium = df[df["Balance"] >= cutoff]
lost_balance = df.loc[df["Exited"] == 1, "Balance"].sum()

st.sidebar.caption(f"Showing {len(df):,} of {len(full):,} customers")
st.sidebar.download_button(
    "Download filtered data", df.drop(columns=["CustomerId"]).to_csv(index=False),
    "filtered_customers.csv", "text/csv", icon=":material/download:", width="stretch",
)

by_age = kpis.segment_table(df, "AgeGroup")
c1, c2, c3 = st.columns(3)
c1.metric("Customers", f"{len(df):,}", border=True, chart_type="bar",
          chart_data=by_age["Customers"].tolist(), help="Bars: customers by age group")
c2.metric("Churn rate", f"{kpis.rate(df):.1%}",
          delta=f"{(kpis.rate(df) - base) * 100:+.1f} pts vs bank", delta_color="inverse",
          border=True, chart_type="area",
          chart_data=kpis.segment_table(df, "Tenure")["ChurnRate"].tolist(),
          help="Line: churn rate by tenure year")
c3.metric("High-value churn", f"{kpis.rate(premium):.1%}" if len(premium) else "n/a",
          border=True, chart_type="bar",
          chart_data=kpis.segment_table(premium, "AgeGroup")["ChurnRate"].tolist()
          if len(premium) else None,
          help="Bars: high-value churn by age group")
c4, c5, c6 = st.columns(3)
c4.metric("Balance lost to churn", f"{lost_balance / 1e6:,.1f}M", border=True, chart_type="bar",
          chart_data=(df["Balance"] * df["Exited"]).groupby(df["AgeGroup"], observed=True).sum().tolist(),
          help="Bars: lost balance by age group")
c5.metric(f"Geographic risk: {worst['Geography']}", f"{worst['RiskIndex']:.2f}", border=True,
          chart_type="bar", chart_data=risk["RiskIndex"].tolist(),
          help="Bars: risk index by country")
c6.metric("Inactive vs active churn", f"{drop:.2f}x" if drop is not None else "n/a",
          border=True, chart_type="bar",
          chart_data=kpis.segment_table(df, "IsActiveMember")["ChurnRate"].tolist(),
          help="Bars: churn rate by activity")

st.subheader("Where churn is highest")
picks = {"Country": "Geography", "Age group": "AgeGroup",
         "Products held": "NumOfProducts", "Balance segment": "BalanceSegment"}
for box, (label, column) in zip(st.columns(4), picks.items()):
    table = kpis.segment_table(df, column)
    table = table[table["Customers"] >= 30]
    if table.empty:
        box.metric(label, "n/a", border=True)
        continue
    top = table["ChurnRate"].idxmax()
    box.metric(label, str(table.at[top, column]), f"{table.at[top, 'ChurnRate']:.1f}% churn",
               delta_color="off", border=True, help=f"{table.at[top, 'Customers']:,} customers")
st.caption("Groups with fewer than 30 customers are skipped.")


def bar(column, title):
    return charts.rate_bar(kpis.segment_table(df, column), column, title, kpis.rate(df))


overview, geo, age, demo, value, drill, predict = st.tabs([
    ":material/dashboard: Overview", ":material/map: Map",
    ":material/timeline: Age & tenure", ":material/group: Demographics",
    ":material/diamond: High-value", ":material/account_tree: Drill-down",
    ":material/psychology: Prediction",
])

with overview:
    if st.button("Play key findings", icon=":material/play_arrow:"):
        text = (
            f"{df['Exited'].sum():,} of {len(df):,} customers in this selection left, "
            f"a churn rate of {kpis.rate(df):.1%} against {base:.1%} for the whole bank. "
            f"{worst['Geography']} has the highest geographic risk, "
            f"{worst['RiskIndex']:.2f} times the bank average. "
            f"The customers who left held {lost_balance / 1e6:,.1f}M in balances."
        )

        def typed():
            for word in text.split():
                yield word + " "
                time.sleep(0.06)

        st.write_stream(typed)
    left, right = st.columns(2)
    left.plotly_chart(charts.donut(df))
    right.plotly_chart(bar("NumOfProducts", "Churn by number of products"))
    left.plotly_chart(bar("IsActiveMember", "Churn by activity (1 = active)"))
    right.plotly_chart(bar("HasCrCard", "Churn by credit card (1 = has card)"))
    choice = st.selectbox("Share of customers vs share of churn", list(FILTERS), key="share")
    column = FILTERS[choice]
    st.plotly_chart(charts.share_bar(kpis.segment_table(df, column), column, f"By {choice.lower()}"))

with geo:
    a, b = st.columns([2, 1])
    style = a.segmented_control("Map style", list(visuals.STYLES), default="Street", key="map_style")
    animate = b.toggle("Animate by age group")
    left, right = st.columns([3, 1])
    left.plotly_chart(
        visuals.country_map(df, visuals.STYLES[style or "Street"], animate),
        config={"scrollZoom": True},
    )
    for row in risk.itertuples():
        right.metric(row.Geography, f"{row.ChurnRate:.1f}%",
                     f"{row.ChurnRate - base * 100:+.1f} pts vs bank",
                     delta_color="inverse", border=True)
    st.plotly_chart(charts.heatmap(df, "Geography", "AgeGroup", "Churn % by country and age"))
    show_table(risk)

with age:
    left, right = st.columns(2)
    left.plotly_chart(bar("AgeGroup", "Churn by age group"))
    right.plotly_chart(bar("TenureGroup", "Churn by tenure group"))
    st.plotly_chart(charts.tenure_animation(df))
    left, right = st.columns(2)
    left.plotly_chart(charts.histogram(df, "Age", "Age distribution"))
    right.plotly_chart(charts.histogram(df, "Tenure", "Tenure distribution"))
    st.plotly_chart(charts.heatmap(df, "AgeGroup", "TenureGroup", "Churn % by age and tenure"))

with demo:
    left, right = st.columns(2)
    left.plotly_chart(bar("Gender", "Churn by gender"))
    right.plotly_chart(bar("CreditBand", "Churn by credit band"))
    left.plotly_chart(bar("BalanceSegment", "Churn by balance segment"))
    right.plotly_chart(charts.box(df, "CreditScore", "Credit score"))
    left.plotly_chart(charts.box(df, "Balance", "Balance"))
    right.plotly_chart(charts.box(df, "EstimatedSalary", "Estimated salary"))
    st.subheader("Churned vs retained (averages)")
    profile = df.groupby("Exited")[
        ["Age", "CreditScore", "Tenure", "Balance", "EstimatedSalary", "NumOfProducts"]
    ].mean()
    st.dataframe(profile.rename(index={0: "Retained", 1: "Churned"}).round(1))

with value:
    st.caption(f"High-value: balance of {cutoff:,.0f} or more (top {share}%).")
    if premium.empty:
        st.info("No high-value customers in this selection.")
    else:
        lost = premium[premium["Exited"] == 1].sort_values("Balance", ascending=False)
        total = premium["Balance"].sum()
        a, b, c = st.columns(3)
        a.metric("High-value customers", f"{len(premium):,}", border=True)
        b.metric("High-value churners", f"{len(lost):,}", border=True)
        c.metric("Share of their balance lost",
                 f"{lost['Balance'].sum() / total:.1%}" if total else "n/a", border=True)
        st.plotly_chart(charts.salary_balance(premium))
        left, right = st.columns(2)
        left.plotly_chart(charts.rate_bar(
            kpis.segment_table(premium, "Geography"), "Geography", "High-value churn by country"))
        right.plotly_chart(charts.rate_bar(
            kpis.segment_table(premium, "AgeGroup"), "AgeGroup", "High-value churn by age"))
        st.dataframe(lost.drop(columns=["CustomerId"]), hide_index=True)

with drill:
    st.plotly_chart(charts.treemap(df))
    choice = st.selectbox("Segment by", list(FILTERS), key="drill")
    column = FILTERS[choice]
    table = kpis.segment_table(df, column)
    show_table(table)
    group = st.selectbox("Open a group", table[column].astype(str))
    st.dataframe(df[df[column].astype(str) == group].drop(columns=["CustomerId"]), hide_index=True)

with predict:
    model, name, scores, importance = get_model(full)
    st.caption(f"{name}, tested on 20% of customers it did not see. Filters do not apply here.")
    for column, (label, score) in zip(st.columns(5), scores.items()):
        column.metric(label, f"{score:.2f}", border=True)
    st.plotly_chart(px.bar(importance, x="Importance", y="Feature", orientation="h",
                           title="What the model relies on"))
    st.subheader("Check one customer")
    with st.form("customer"):
        a, b, c = st.columns(3)
        row = {
            "Geography": a.selectbox("Geography", sorted(full["Geography"].unique())),
            "Gender": b.selectbox("Gender", sorted(full["Gender"].unique())),
            "CreditScore": c.number_input("Credit score", 300, 900, 650),
            "Age": a.number_input("Age", 18, 100, 40),
            "Tenure": b.number_input("Tenure (years)", 0, 50, 5),
            "Balance": c.number_input("Balance", 0.0, value=50000.0),
            "NumOfProducts": a.number_input("Products", 1, 4, 1),
            "HasCrCard": int(b.checkbox("Has credit card", True)),
            "IsActiveMember": int(c.checkbox("Active member", True)),
            "EstimatedSalary": a.number_input("Estimated salary", 0.0, value=100000.0),
        }
        submitted = st.form_submit_button("Predict")
    if submitted:
        risk_score = model.predict_proba(pd.DataFrame([row])[FEATURES])[0, 1]
        st.plotly_chart(visuals.gauge(round(float(risk_score) * 100)))