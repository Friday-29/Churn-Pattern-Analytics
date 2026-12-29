"""Real map, risk gauge and chart animations."""
import json
from urllib.request import urlopen

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.charts import ISO, SCALE

GEO_URL = "https://raw.githubusercontent.com/johan/world.geo.json/master/countries.geo.json"
CENTER = {"France": (46.6, 2.4), "Germany": (51.1, 10.4), "Spain": (40.2, -3.6)}
STYLES = {"Street": "carto-voyager", "Dark": "carto-darkmatter", "Light": "carto-positron"}

GROW_CSS = """
<style>
.barlayer .point path {transform-box: fill-box; transform-origin: bottom;
  animation: grow .9s ease-out backwards;}
.pielayer .trace {transform-box: fill-box; transform-origin: center;
  animation: spin .9s ease-out backwards;}
@keyframes grow {from {transform: scaleY(0);}}
@keyframes spin {from {transform: rotate(-120deg) scale(.6); opacity: 0;}}
</style>
"""


def animate_charts():
    st.html(GROW_CSS)


@st.cache_data(show_spinner=False)
def load_borders():
    with urlopen(GEO_URL, timeout=10) as response:
        world = json.load(response)
    features = [f for f in world["features"] if f.get("id") in ISO.values()]
    return {"type": "FeatureCollection", "features": features}


def country_map(df, style, by_age=False):
    keys = ["Geography", "AgeGroup"] if by_age else ["Geography"]
    data = (
        df.groupby(keys, observed=True)["Exited"]
        .agg(Customers="count", Churned="sum", ChurnRate="mean")
        .reset_index()
    )
    data["ChurnRate"] *= 100
    data["Code"] = data["Geography"].map(ISO)
    data["lat"] = [CENTER[c][0] for c in data["Geography"]]
    data["lon"] = [CENTER[c][1] for c in data["Geography"]]
    if by_age:
        data["AgeGroup"] = data["AgeGroup"].astype(str)

    common = dict(
        color="ChurnRate", color_continuous_scale=SCALE,
        range_color=(0, max(data["ChurnRate"].max(), 1)),
        hover_name="Geography", map_style=style, zoom=3.6,
        center={"lat": 46.5, "lon": 3.0}, height=580,
        animation_frame="AgeGroup" if by_age else None,
    )
    try:
        fig = px.choropleth_map(
            data, geojson=load_borders(), locations="Code", opacity=0.6,
            hover_data={"Code": False, "Customers": True, "Churned": True,
                        "ChurnRate": ":.1f"},
            **common,
        )
        if not by_age:
            fig.add_trace(go.Scattermap(
                lat=data["lat"], lon=data["lon"], mode="markers", showlegend=False,
                marker={"size": 18 + 30 * data["Churned"] / max(data["Churned"].max(), 1),
                        "color": "#0B1220", "opacity": 0.75},
                text=[f"{g}: {n:,} churned" for g, n in zip(data["Geography"], data["Churned"])],
                hoverinfo="text",
            ))
    except (OSError, ValueError):
        fig = px.scatter_map(data, lat="lat", lon="lon", size="Customers", size_max=50, **common)
    fig.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 0})
    return fig


def gauge(score):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score, number={"suffix": " / 100"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "#E2E8F0", "thickness": 0.25},
            "steps": [
                {"range": [0, 35], "color": "#0F766E"},
                {"range": [35, 65], "color": "#B45309"},
                {"range": [65, 100], "color": "#BE123C"},
            ],
        },
    ))
    fig.update_layout(height=280, margin={"l": 30, "r": 30, "t": 30, "b": 10})
    return fig