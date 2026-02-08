"""Page 3 — Temporal Heatmap: spot seasonal patterns and anomalies."""

import streamlit as st
import pandas as pd
import plotly.express as px

from utils.data import load_data
from utils.constants import CATEGORY_ORDER, MONTH_ORDER

# ── sidebar ──────────────────────────────────────────────────────────────────
st.sidebar.title("🇦🇪 Dubai CPI")
st.sidebar.caption("Data: Dubai Statistics Center\nBase Year: 2021 = 100")

df_general, df_categories = load_data()

# Build options: General Index + all categories
available_cats = [c for c in CATEGORY_ORDER if c in df_categories["category"].unique()]
options = ["General Index"] + available_cats

selected = st.sidebar.selectbox("Category", options, index=0, key="hm_category")

mode = st.sidebar.radio(
    "Display mode",
    ["CPI Level", "Month-over-Month % Change"],
    key="hm_mode",
)

# ── build the pivot table ────────────────────────────────────────────────────
st.title("🗓️ Temporal Heatmap")

if selected == "General Index":
    df_src = df_general.copy()
else:
    df_src = df_categories[df_categories["category"] == selected].copy()

df_src["month_name"] = df_src["date"].dt.month_name()

if mode == "CPI Level":
    value_col = "price_index"
    color_scale = "YlOrRd"
    midpoint = None
    fmt = ".1f"
    chart_title = f"{selected} — CPI Level by Month & Year"
else:
    value_col = "mom_change"
    color_scale = "RdBu_r"
    midpoint = 0
    fmt = ".1f"
    chart_title = f"{selected} — Month-over-Month % Change"

pivot = df_src.pivot_table(
    index="year", columns="month_name", values=value_col, aggfunc="mean"
)

# Reorder columns to Jan–Dec
pivot = pivot.reindex(columns=[m for m in MONTH_ORDER if m in pivot.columns])

fig = px.imshow(
    pivot,
    color_continuous_scale=color_scale,
    color_continuous_midpoint=midpoint,
    text_auto=fmt,
    aspect="auto",
    template="plotly_white",
    labels={"x": "Month", "y": "Year", "color": value_col.replace("_", " ").title()},
    title=chart_title,
)

fig.update_layout(height=500)

st.plotly_chart(fig, use_container_width=True, key="heatmap_main")

st.caption(
    "This heatmap reveals seasonal patterns in Dubai's CPI. "
    "Categories like Recreation & Culture and Restaurants & Hotels "
    "tend to peak during the winter tourism season (Oct–Mar) when visitor "
    "demand drives prices higher. Housing & Utilities shows a steadier upward "
    "trend reflecting structural rent increases."
)
