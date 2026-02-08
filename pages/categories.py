"""Page 2 — Category Deep-Dive: compare individual categories over time."""

import streamlit as st
import pandas as pd
import plotly.express as px

from utils.data import load_data
from utils.constants import CATEGORY_COLORS, CATEGORY_ORDER

# ── sidebar ──────────────────────────────────────────────────────────────────
st.sidebar.title("🇦🇪 Dubai CPI")
st.sidebar.caption("Data: Dubai Statistics Center\nBase Year: 2021 = 100")

df_general, df_categories = load_data()

available_cats = [c for c in CATEGORY_ORDER if c in df_categories["category"].unique()]

selected_cats = st.sidebar.multiselect(
    "Select categories",
    options=available_cats,
    default=[c for c in ["Housing & Utilities", "Food & Beverages", "Transport", "Education"] if c in available_cats],
    key="cat_select",
)

year_min = int(df_categories["year"].min())
year_max = int(df_categories["year"].max())

year_range = st.sidebar.slider(
    "Year range",
    min_value=year_min,
    max_value=year_max,
    value=(year_min, year_max),
    key="cat_year_slider",
)

# ── filter data ──────────────────────────────────────────────────────────────
st.title("🔍 Category Deep-Dive")

if not selected_cats:
    st.info("Select at least one category from the sidebar.")
    st.stop()

mask = (
    df_categories["category"].isin(selected_cats)
    & df_categories["year"].between(*year_range)
)
df_filtered = df_categories[mask].copy()

if df_filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# ── line chart — all selected categories ─────────────────────────────────────
fig_line = px.line(
    df_filtered,
    x="date",
    y="price_index",
    color="category",
    color_discrete_map=CATEGORY_COLORS,
    template="plotly_white",
    labels={"date": "Date", "price_index": "CPI", "category": "Category"},
    title="CPI Trends — Selected Categories",
)

fig_line.update_traces(
    hovertemplate="<b>%{fullData.name}</b><br>%{x|%b %Y}<br>CPI: %{y:.2f}<extra></extra>"
)

st.plotly_chart(fig_line, use_container_width=True, key="cat_line")

# ── small multiples ──────────────────────────────────────────────────────────
fig_facet = px.line(
    df_filtered,
    x="date",
    y="price_index",
    color="category",
    facet_col="category",
    facet_col_wrap=2,
    color_discrete_map=CATEGORY_COLORS,
    template="plotly_white",
    labels={"date": "Date", "price_index": "CPI", "category": "Category"},
    title="Individual Category Panels",
)

fig_facet.update_traces(
    hovertemplate="%{x|%b %Y}<br>CPI: %{y:.2f}<extra></extra>"
)
fig_facet.update_layout(showlegend=False, height=300 * ((len(selected_cats) + 1) // 2))
fig_facet.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

st.plotly_chart(fig_facet, use_container_width=True, key="cat_facet")

# ── summary statistics table ─────────────────────────────────────────────────
st.subheader("Summary Statistics")


@st.cache_data
def compute_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Compute summary statistics per category."""
    stats = []
    for cat, grp in df.groupby("category"):
        grp_sorted = grp.sort_values("date")
        earliest = grp_sorted["price_index"].iloc[0]
        latest = grp_sorted["price_index"].iloc[-1]
        stats.append(
            {
                "Category": cat,
                "Min": grp["price_index"].min(),
                "Max": grp["price_index"].max(),
                "Mean": grp["price_index"].mean(),
                "Std": grp["price_index"].std(),
                "Latest": latest,
                "Total % Change": (latest / earliest * 100) - 100,
            }
        )
    return pd.DataFrame(stats)


summary = compute_summary(df_filtered)

st.dataframe(
    summary,
    column_config={
        "Min": st.column_config.NumberColumn(format="%.2f"),
        "Max": st.column_config.NumberColumn(format="%.2f"),
        "Mean": st.column_config.NumberColumn(format="%.2f"),
        "Std": st.column_config.NumberColumn(format="%.2f"),
        "Latest": st.column_config.NumberColumn(format="%.2f"),
        "Total % Change": st.column_config.NumberColumn(format="%.2f%%"),
    },
    hide_index=True,
    use_container_width=True,
    key="cat_summary_table",
)
