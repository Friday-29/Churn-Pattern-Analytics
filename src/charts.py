"""Plotly charts for the dashboard."""
import plotly.express as px

STATUS = {"Retained": "#38BDF8", "Churned": "#FB7185"}
COUNTRY = {"France": "#38BDF8", "Germany": "#FB7185", "Spain": "#FBBF24"}
SCALE = ["#1E3A5F", "#38BDF8", "#FBBF24", "#FB7185"]
ISO = {"France": "FRA", "Spain": "ESP", "Germany": "DEU"}
CLEAR = "rgba(0,0,0,0)"


def _status(df):
    return df.assign(Status=df["Exited"].map({0: "Retained", 1: "Churned"}))


def rate_bar(table, column, title, average=None):
    fig = px.bar(
        table, x=column, y="ChurnRate", text="ChurnRate", title=title,
        color="ChurnRate", color_continuous_scale=SCALE,
        hover_data=["Customers", "Churned"],
        labels={"ChurnRate": "Churn rate (%)"},
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    if average is not None:
        fig.add_hline(y=average * 100, line_dash="dash", annotation_text="average")
    fig.update_layout(coloraxis_showscale=False)
    return fig


def share_bar(table, column, title):
    data = table.rename(columns={"ShareOfCustomers": "Customers %", "ShareOfChurn": "Churn %"})
    return px.bar(
        data, x=column, y=["Customers %", "Churn %"], barmode="group", title=title,
        labels={"value": "Share (%)", "variable": ""},
        color_discrete_sequence=[STATUS["Retained"], STATUS["Churned"]],
    )


def donut(df):
    data = _status(df)["Status"].value_counts().reset_index()
    fig = px.pie(
        data, names="Status", values="count", hole=0.65, title="Retained vs churned",
        color="Status", color_discrete_map=STATUS,
    )
    fig.add_annotation(
        text=f"<b>{df['Exited'].mean():.1%}</b><br>churn",
        x=0.5, y=0.5, showarrow=False, font_size=22,
    )
    return fig


def histogram(df, column, title):
    return px.histogram(
        _status(df), x=column, color="Status", barmode="overlay", nbins=30,
        opacity=0.7, title=title, color_discrete_map=STATUS,
    )


def box(df, column, title):
    return px.box(
        _status(df), x="Status", y=column, color="Status", title=title,
        color_discrete_map=STATUS,
    )


def country_map(table):
    data = table.assign(Code=table["Geography"].map(ISO))
    fig = px.choropleth(
        data, locations="Code", color="ChurnRate", hover_name="Geography",
        hover_data={"Code": False, "Customers": True, "ChurnRate": ":.1f"},
        color_continuous_scale=SCALE, title="Churn rate by country (%)",
    )
    fig.update_geos(
        scope="europe", fitbounds="locations", showcountries=True,
        bgcolor=CLEAR, landcolor="#1B2740", countrycolor="#3B4A6B",
    )
    fig.update_layout(height=460, margin={"l": 0, "r": 0, "b": 0})
    return fig


def heatmap(df, rows, columns, title):
    pivot = df.pivot_table(
        index=rows, columns=columns, values="Exited", aggfunc="mean", observed=True
    ) * 100
    return px.imshow(
        pivot, text_auto=".1f", aspect="auto", title=title,
        color_continuous_scale=SCALE, labels={"color": "Churn %"},
    )


def tenure_animation(df):
    data = (
        df.pivot_table(index="Tenure", columns="Geography", values="Exited", aggfunc="mean")
        .mul(100)
        .reset_index()
        .melt(id_vars="Tenure", var_name="Geography", value_name="ChurnRate")
        .sort_values("Tenure")
    )
    return px.bar(
        data, x="Geography", y="ChurnRate", color="Geography",
        animation_frame="Tenure", color_discrete_map=COUNTRY,
        range_y=[0, data["ChurnRate"].max() * 1.15],
        category_orders={"Geography": list(COUNTRY)},
        title="Press play: churn by country across tenure years",
        labels={"ChurnRate": "Churn rate (%)"},
    )


def treemap(df):
    data = df.astype({"AgeGroup": str})
    fig = px.treemap(
        data, path=[px.Constant("All"), "Geography", "Gender", "AgeGroup"],
        color="Exited", color_continuous_scale=SCALE,
        title="Click a block to drill down (size: customers, colour: churn rate)",
    )
    fig.update_layout(height=560, coloraxis_colorbar_tickformat=".0%")
    return fig


def salary_balance(df):
    return px.scatter(
        _status(df), x="EstimatedSalary", y="Balance", color="Status", opacity=0.55,
        title="Salary vs balance", color_discrete_map=STATUS, render_mode="webgl",
    )