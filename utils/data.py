"""Data loading, cleaning, and harmonization for the Dubai CPI dashboard."""

from pathlib import Path

import pandas as pd
import streamlit as st

from utils.constants import NAME_MAP, MONTH_ORDER

# CSV lives at the repo root (one level up from utils/)
_CSV_PATH = Path(__file__).resolve().parents[1] / "Consumer_Price_Index.csv"

MONTH_TO_NUM = {m: i + 1 for i, m in enumerate(MONTH_ORDER)}


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load, clean, and harmonize the CPI CSV.

    Returns
    -------
    df_general : pd.DataFrame
        Time series for the General Index only.
    df_categories : pd.DataFrame
        All category-level rows (excluding General Index) with harmonized
        names, derived columns (yoy_change, mom_change, weighted_contribution).
    """
    df = pd.read_csv(_CSV_PATH)

    # --- basic cleanup -------------------------------------------------------
    # Strip whitespace from all string columns
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    # Map raw English names → canonical names
    df["category"] = df["main_expenditure_groups_en"].map(NAME_MAP)

    # Drop rows that didn't match (shouldn't happen, but safety net)
    df = df.dropna(subset=["category"])

    # Proper numeric types
    df["price_index"] = pd.to_numeric(df["price_index"], errors="coerce")
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce")
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype(int)

    # Build a proper date column
    df["month_num"] = df["month_en"].map(MONTH_TO_NUM)
    df["date"] = pd.to_datetime(
        df[["year", "month_num"]].rename(columns={"month_num": "month"}).assign(day=1)
    )

    # Drop Arabic & ID columns
    df = df.drop(
        columns=[
            "id",
            "main_expenditure_groups_ar",
            "month_ar",
            "main_expenditure_groups_en",
            "month_num",
        ],
        errors="ignore",
    )

    # Sort chronologically within each category
    df = df.sort_values(["category", "date"]).reset_index(drop=True)

    # --- split General Index from categories ---------------------------------
    df_general = df[df["category"] == "General Index"].copy()
    df_categories = df[df["category"] != "General Index"].copy()

    # --- derived columns (categories only) -----------------------------------
    df_categories["yoy_change"] = (
        df_categories.groupby("category")["price_index"].pct_change(periods=12) * 100
    )
    df_categories["mom_change"] = (
        df_categories.groupby("category")["price_index"].pct_change(periods=1) * 100
    )
    df_categories["weighted_contribution"] = (
        df_categories["weight"] / 100
    ) * df_categories["price_index"]

    # --- derived columns for General Index -----------------------------------
    df_general["yoy_change"] = df_general["price_index"].pct_change(periods=12) * 100
    df_general["mom_change"] = df_general["price_index"].pct_change(periods=1) * 100

    return df_general, df_categories
