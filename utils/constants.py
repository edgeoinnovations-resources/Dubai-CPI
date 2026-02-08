"""Color maps, category order, and display name constants for the CPI dashboard."""

import plotly.express as px

# Ordered by approximate weight descending (Housing heaviest, Tobacco lightest)
CATEGORY_ORDER = [
    "Housing & Utilities",
    "Food & Beverages",
    "Transport",
    "Education",
    "Restaurants & Hotels",
    "Communication & IT",
    "Personal Care & Misc.",
    "Clothing & Footwear",
    "Furnishings & Household",
    "Recreation & Culture",
    "Insurance & Financial",
    "Health",
    "Tobacco",
]

# 13 categories need 13 distinct colors — combine two qualitative palettes
_palette = (
    px.colors.qualitative.Set3
    + px.colors.qualitative.Pastel1
    + px.colors.qualitative.Bold
)

CATEGORY_COLORS = {cat: _palette[i] for i, cat in enumerate(CATEGORY_ORDER)}

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Mapping from raw English names (both old and new conventions) → canonical name
NAME_MAP = {
    # General index
    "General index number": "General Index",
    "General Index": "General Index",
    # Categories — old names
    "Food and beverages group": "Food & Beverages",
    "Tobacco group": "Tobacco",
    "Clothing and Footwear group": "Clothing & Footwear",
    "Housing/water/electricity/gas/other fuels group": "Housing & Utilities",
    "Furnishings/household equipment/routine household maintenance group": "Furnishings & Household",
    "Health group": "Health",
    "Transport group": "Transport",
    "Communication group": "Communication & IT",
    "Recreation and Culture group": "Recreation & Culture",
    "Education group": "Education",
    "Restaurants and hotels group": "Restaurants & Hotels",
    "Miscellaneous Goods and Services group": "Personal Care & Misc.",
    # Categories — new names
    "Food and beverages": "Food & Beverages",
    "Tobacco": "Tobacco",
    "Clothing and footwear": "Clothing & Footwear",
    "Housing/ water/ electricity/ gas and other fuels": "Housing & Utilities",
    "Furnishings/ household equipment and routine household maintenance": "Furnishings & Household",
    "Health": "Health",
    "Transport": "Transport",
    "Information and communication": "Communication & IT",
    "Recreation/ sport and culture": "Recreation & Culture",
    "Education": "Education",
    "Restaurants and accommodation services": "Restaurants & Hotels",
    "Insurance and financial services": "Insurance & Financial",
    "Personal care/ social protection and miscellaneous goods and services": "Personal Care & Misc.",
}
