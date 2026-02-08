"""Page 4 — Basket & Weights: CPI composition and weighted contributions."""

import streamlit as st
import pandas as pd
import plotly.express as px

from utils.data import load_data
from utils.constants import CATEGORY_COLORS, CATEGORY_ORDER

# ── sidebar ──────────────────────────────────────────────────────────────────
st.sidebar.title("🇦🇪 Dubai CPI")
st.sidebar.caption("Data: Dubai Statistics Center\nBase Year: 2021 = 100")

df_general, df_categories = load_data()

st.title("⚖️ Basket Composition & Weighted Contributions")

# ── 1. Treemap — latest basket weights ───────────────────────────────────────
latest_date = df_categories["date"].max()
latest = df_categories[df_categories["date"] == latest_date].copy()

st.subheader("Current Basket Weights")

fig_tree = px.treemap(
    latest,
    path=["category"],
    values="weight",
    color="price_index",
    color_continuous_scale="RdYlGn_r",
    template="plotly_white",
    title=f"CPI Basket Composition ({latest_date.strftime('%b %Y')})",
    hover_data={"weight": ":.2f", "price_index": ":.2f"},
)

fig_tree.update_traces(
    hovertemplate="<b>%{label}</b><br>Weight: %{value:.2f}%<br>CPI: %{color:.2f}<extra></extra>"
)

st.plotly_chart(fig_tree, use_container_width=True, key="weights_treemap")

# ── 2. Stacked bar — weighted contributions over time ────────────────────────
st.subheader("Weighted Contributions to General Index Over Time")


@st.cache_data
def get_monthly_contributions(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate weighted contributions per category per month."""
    return (
        df.groupby(["date", "category"], as_index=False)["weighted_contribution"]
        .sum()
    )


monthly_contrib = get_monthly_contributions(df_categories)

# Ensure consistent ordering
monthly_contrib["category"] = pd.Categorical(
    monthly_contrib["category"], categories=CATEGORY_ORDER, ordered=True
)
monthly_contrib = monthly_contrib.sort_values(["date", "category"])

fig_stack = px.bar(
    monthly_contrib,
    x="date",
    y="weighted_contribution",
    color="category",
    color_discrete_map=CATEGORY_COLORS,
    template="plotly_white",
    labels={
        "date": "Date",
        "weighted_contribution": "Weighted Contribution",
        "category": "Category",
    },
    title="Category Weighted Contributions (Stacked)",
)

fig_stack.update_traces(
    hovertemplate="<b>%{fullData.name}</b><br>%{x|%b %Y}<br>Contribution: %{y:.2f}<extra></extra>"
)
fig_stack.update_layout(
    barmode="stack",
    height=550,
    legend=dict(orientation="h", yanchor="top", y=-0.15, xanchor="center", x=0.5),
)

st.plotly_chart(fig_stack, use_container_width=True, key="weights_stacked")

# ── 3. Weight change comparison ─────────────────────────────────────────────
st.subheader("Basket Weight Changes (Old vs. New Classification)")

st.info(
    "Dubai's CPI basket was rebased around 2021–2022. The weights shifted to "
    "reflect updated household spending patterns. The chart below compares the "
    "old-era weights (pre-2022) with the new-era weights (2022 onward). "
    "Categories like 'Insurance & Financial' were introduced in the new basket."
)


@st.cache_data
def get_weight_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """Get distinct weights per category for old (pre-2022) and new (2022+) eras."""
    df = df.copy()
    df["era"] = df["date"].dt.year.apply(lambda y: "Pre-2022" if y < 2022 else "2022+")

    weight_by_era = (
        df.groupby(["era", "category"], as_index=False)["weight"]
        .apply(lambda s: s.mode().iloc[0] if not s.mode().empty else s.iloc[0])
    )
    return weight_by_era


weight_comp = get_weight_comparison(df_categories)

# Order categories consistently
weight_comp["category"] = pd.Categorical(
    weight_comp["category"], categories=CATEGORY_ORDER, ordered=True
)
weight_comp = weight_comp.sort_values("category")

fig_compare = px.bar(
    weight_comp,
    x="category",
    y="weight",
    color="era",
    barmode="group",
    template="plotly_white",
    labels={"category": "", "weight": "Weight (%)", "era": "Era"},
    title="Basket Weight Comparison: Pre-2022 vs. 2022+",
    color_discrete_map={"Pre-2022": "#636EFA", "2022+": "#EF553B"},
)

fig_compare.update_traces(
    hovertemplate="<b>%{x}</b><br>Weight: %{y:.2f}%<extra></extra>"
)
fig_compare.update_layout(
    xaxis_tickangle=-45,
    height=500,
)

st.plotly_chart(fig_compare, use_container_width=True, key="weights_comparison")
