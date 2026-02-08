import streamlit as st

st.set_page_config(
    page_title="Dubai CPI Dashboard",
    page_icon="🇦🇪",
    layout="wide",
    initial_sidebar_state="expanded",
)

overview = st.Page("pages/overview.py", title="Overview", icon="📈", default=True)
categories = st.Page("pages/categories.py", title="Category Deep-Dive", icon="🔍")
heatmap = st.Page("pages/heatmap.py", title="Temporal Heatmap", icon="🗓️")
weights = st.Page("pages/weights.py", title="Basket & Weights", icon="⚖️")

pg = st.navigation([overview, categories, heatmap, weights])
pg.run()
