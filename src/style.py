"""Page styling, animations and header."""
import streamlit as st

CSS = """
<style>
.block-container {padding-top: 3rem; max-width: 100%;}
@keyframes rise {from {opacity: 0; transform: translateY(16px);}}
@keyframes flow {to {background-position: 200% 50%;}}
.hero {padding: 1.4rem 1.8rem; border-radius: 16px;
  background: linear-gradient(90deg, #0F766E, #1D4ED8, #6D28D9, #0F766E);
  background-size: 200% 100%; animation: flow 10s linear infinite;}
.hero h1 {color: #fff; margin: 0; padding: 0; font-size: 1.8rem;}
.hero p {color: #E2E8F0; margin: .3rem 0 0;}
[data-testid="stMetric"] {background: #151F32;
  animation: rise .6s ease backwards; transition: transform .2s, box-shadow .2s;}
[data-testid="stMetric"]:hover {transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(45, 212, 191, .25);}
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
  animation: rise .7s ease backwards;}
@media (prefers-reduced-motion: reduce) {* {animation: none !important;}}
</style>
"""

HEADER = """
<div class="hero">
  <h1>European Bank Churn Analytics</h1>
  <p>Who leaves, where they are and how much balance goes with them</p>
</div>
"""


def apply_style():
    st.html(CSS)
    st.html(HEADER)