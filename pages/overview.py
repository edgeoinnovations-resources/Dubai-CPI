"""Page 1 — Overview: headline inflation trends at a glance."""

import pandas as pd
import streamlit as st
import plotly.express as px

from utils.data import load_data
from utils.constants import CATEGORY_COLORS, CATEGORY_ORDER

# ── sidebar branding ─────────────────────────────────────────────────────────
st.sidebar.title("🇦🇪 Dubai CPI")
st.sidebar.caption("Data: Dubai Statistics Center\nBase Year: 2021 = 100")

# ── data ─────────────────────────────────────────────────────────────────────
df_general, df_categories = load_data()

st.title("🇦🇪 Dubai Consumer Price Index — Overview")

# ── metrics row ──────────────────────────────────────────────────────────────
latest_date = df_general["date"].max()
latest_gen = df_general.loc[df_general["date"] == latest_date].iloc[0]

prev_month_date = latest_date - pd.DateOffset(months=1)
prev_gen = df_general.loc[df_general["date"] == prev_month_date]

mom_delta = None
if not prev_gen.empty:
    mom_delta = round(latest_gen["price_index"] - prev_gen.iloc[0]["price_index"], 2)

yoy_rate = latest_gen["yoy_change"]

latest_cats = df_categories[df_categories["date"] == latest_date]
if not latest_cats.empty:
    highest = latest_cats.loc[latest_cats["price_index"].idxmax()]
    lowest = latest_cats.loc[latest_cats["price_index"].idxmin()]
else:
    highest = lowest = None

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    label=f"General CPI ({latest_date.strftime('%b %Y')})",
    value=f"{latest_gen['price_index']:.2f}",
    delta=f"{mom_delta:+.2f} MoM" if mom_delta is not None else "N/A",
)

c2.metric(
    label="Year-over-Year Inflation",
    value=f"{yoy_rate:.2f}%" if pd.notna(yoy_rate) else "N/A",
)

if highest is not None:
    c3.metric(
        label=f"Highest: {highest['category']}",
        value=f"{highest['price_index']:.2f}",
    )
    c4.metric(
        label=f"Lowest: {lowest['category']}",
        value=f"{lowest['price_index']:.2f}",
    )

# ── main line chart — General Index ─────────────────────────────────────────
fig_line = px.line(
    df_general,
    x="date",
    y="price_index",
    template="plotly_white",
    labels={"date": "Date", "price_index": "CPI (Base 2021 = 100)"},
    title="General Consumer Price Index",
)

fig_line.update_traces(
    hovertemplate="<b>%{x|%b %Y}</b><br>CPI: %{y:.2f}<extra></extra>"
)

fig_line.update_xaxes(
    rangeslider_visible=True,
    rangeselector=dict(
        buttons=[
            dict(count=1, label="1Y", step="year", stepmode="backward"),
            dict(count=3, label="3Y", step="year", stepmode="backward"),
            dict(count=5, label="5Y", step="year", stepmode="backward"),
            dict(step="all", label="All"),
        ]
    ),
)

st.plotly_chart(fig_line, use_container_width=True, key="overview_general_line")

# ── bar chart — latest YoY % change by category ────────────────────────────
latest_yoy = df_categories[df_categories["date"] == latest_date].dropna(
    subset=["yoy_change"]
)

if not latest_yoy.empty:
    latest_yoy = latest_yoy.sort_values("yoy_change", ascending=True)

    fig_bar = px.bar(
        latest_yoy,
        x="yoy_change",
        y="category",
        orientation="h",
        color="category",
        color_discrete_map=CATEGORY_COLORS,
        template="plotly_white",
        labels={"yoy_change": "Year-over-Year Change (%)", "category": ""},
        title=f"Year-over-Year CPI Change by Category ({latest_date.strftime('%b %Y')})",
    )

    fig_bar.update_traces(
        hovertemplate="<b>%{y}</b><br>YoY Change: %{x:.2f}%<extra></extra>"
    )
    fig_bar.update_layout(showlegend=False)

    st.plotly_chart(fig_bar, use_container_width=True, key="overview_yoy_bar")
