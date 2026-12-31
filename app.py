import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Global Superstore | Analytics",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0E1525;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #151F33;
}

/* MAIN TITLE */

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #FFFFFF;
    margin-bottom: 0px;
}

.subtitle {
    color: #9BAAC4;
    font-size: 15px;
    margin-bottom: 25px;
}

/* KPI CARDS */

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1C2B45, #243956);
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #344968;
}

[data-testid="stMetricLabel"] {
    color: #A9BAD3;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF;
    font-weight: bold;
}

/* HEADINGS */

h1, h2, h3 {
    color: white !important;
}

/* CHART BACKGROUND */

div[data-testid="stPlotlyChart"] {
    background-color: #17243A;
    padding: 10px;
    border-radius: 12px;
}

/* BUTTON STYLE */

.stButton button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: bold;
    width: 100%;
}

.stButton button:hover {
    background-color: #1D4ED8;
    color: white;
}

/* SIDEBAR LABEL COLORS */

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown p {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

/* SIDEBAR HEADINGS */

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #60A5FA !important;
}

/* SELECTED FILTER TEXT */

[data-testid="stSidebar"] [data-baseweb="select"] {
    color: #FFFFFF !important;
}

/* DATE INPUT TEXT */

[data-testid="stSidebar"] input {
    color: #FFFFFF !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():

    BASE_DIR = Path(__file__).parent

    possible_files = [
        "Global_Superstore_Cleaned.csv",
        "Sample - Superstore.csv.csv",
        "Sample - Superstore.csv"
    ]

    csv_file = None

    for filename in possible_files:
        file_path = BASE_DIR / filename
        if file_path.exists():
            csv_file = file_path
            break

    if csv_file is None:
        available_files = [
            file.name for file in BASE_DIR.glob("*.csv")
        ]
        raise FileNotFoundError(
            "Dataset not found. CSV files available in the app folder: "
            + str(available_files)
        )

    # Try several encodings (latin-1 is last because it accepts any byte)
    for encoding in ["utf-8-sig", "cp1252", "latin-1"]:
        try:
            df = pd.read_csv(csv_file, encoding=encoding)
            break
        except UnicodeDecodeError:
            continue

    df.columns = df.columns.str.strip()

    df["Order Date"] = pd.to_datetime(
        df["Order Date"], errors="coerce"
    )

    df["Month"] = df["Order Date"].dt.to_period("M").astype(str)

    return df


df = load_data()


# ==========================================
# DASHBOARD HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🌎 Global Superstore Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Advanced Business Intelligence | Sales | Profit | Orders | Performance</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("⚙️ Dashboard Controls")
st.sidebar.caption("Customize your analytics")

all_regions = sorted(df["Region"].dropna().unique().tolist())
all_categories = sorted(df["Category"].dropna().unique().tolist())
all_segments = sorted(df["Segment"].dropna().unique().tolist())

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

if "regions" not in st.session_state:
    st.session_state.regions = all_regions.copy()

if "categories" not in st.session_state:
    st.session_state.categories = all_categories.copy()

if "segments" not in st.session_state:
    st.session_state.segments = all_segments.copy()

if "dates" not in st.session_state:
    st.session_state.dates = (min_date, max_date)


# RESET FUNCTION

def reset_filters():

    st.session_state.regions = all_regions.copy()
    st.session_state.categories = all_categories.copy()
    st.session_state.segments = all_segments.copy()
    st.session_state.dates = (min_date, max_date)


# RESET BUTTON

st.sidebar.button(
    "🔄 Reset All Filters",
    on_click=reset_filters,
    use_container_width=True
)

st.sidebar.divider()

regions = st.sidebar.multiselect(
    "🌍 Select Region",
    all_regions,
    key="regions"
)

categories = st.sidebar.multiselect(
    "📦 Select Category",
    all_categories,
    key="categories"
)

segments = st.sidebar.multiselect(
    "👥 Select Segment",
    all_segments,
    key="segments"
)

date_range = st.sidebar.date_input(
    "📅 Select Order Date Range",
    min_value=min_date,
    max_value=max_date,
    key="dates"
)


# ==========================================
# FILTER DATA
# ==========================================

filtered = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Segment"].isin(segments))
].copy()

if len(date_range) == 2:

    filtered = filtered[
        (filtered["Order Date"] >= pd.Timestamp(date_range[0])) &
        (filtered["Order Date"] < pd.Timestamp(date_range[1]) + pd.Timedelta(days=1))
    ]

if filtered.empty:

    st.warning("⚠️ No data found. Please change your filters.")
    st.stop()


# ==========================================
# BUSINESS OVERVIEW - KPI CARDS
# ==========================================

st.subheader("📊 Business Overview")

c1, c2, c3, c4 = st.columns(4)

total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
total_orders = filtered["Order ID"].nunique()
total_quantity = filtered["Quantity"].sum()

c1.metric("💰 Total Sales", f"${total_sales:,.2f}")
c2.metric("📈 Total Profit", f"${total_profit:,.2f}")
c3.metric("🛒 Total Orders", f"{total_orders:,}")
c4.metric("📦 Total Quantity", f"{total_quantity:,}")

st.divider()


# ==========================================
# CHART 1 - MONTHLY SALES TREND
# ==========================================

st.subheader("1. 📈 Monthly Sales Trend")

monthly = (
    filtered.groupby("Month", as_index=False)["Sales"]
    .sum()
    .sort_values("Month")
)

fig1 = px.line(
    monthly,
    x="Month",
    y="Sales",
    markers=True,
    title="Monthly Sales Performance",
    template="plotly_dark"
)

fig1.update_traces(
    line=dict(width=3),
    marker=dict(size=8)
)

fig1.update_layout(
    hovermode="x unified",
    plot_bgcolor="#17243A",
    paper_bgcolor="#17243A"
)

st.plotly_chart(fig1, use_container_width=True)


# ==========================================
# CHART 2 - SALES BY REGION
# CHART 3 - PROFIT BY CATEGORY
# ==========================================

col1, col2 = st.columns(2)

with col1:

    st.subheader("2. 🌍 Sales by Region")

    region_data = filtered.groupby(
        "Region", as_index=False
    )["Sales"].sum()

    fig2 = px.bar(
        region_data,
        x="Region",
        y="Sales",
        color="Region",
        title="Regional Sales Performance",
        template="plotly_dark"
    )

    fig2.update_layout(
        plot_bgcolor="#17243A",
        paper_bgcolor="#17243A"
    )

    st.plotly_chart(fig2, use_container_width=True)


with col2:

    st.subheader("3. 📊 Profit by Category")

    category_data = filtered.groupby(
        "Category", as_index=False
    )["Profit"].sum()

    # Bar chart, because a pie chart cannot show negative profit
    fig3 = px.bar(
        category_data,
        x="Category",
        y="Profit",
        color="Category",
        title="Category Profit Distribution",
        template="plotly_dark"
    )

    fig3.update_layout(
        plot_bgcolor="#17243A",
        paper_bgcolor="#17243A"
    )

    st.plotly_chart(fig3, use_container_width=True)


# ==========================================
# CHART 4 - SALES BY SEGMENT
# CHART 5 - TOP 10 PRODUCTS
# ==========================================

col3, col4 = st.columns(2)

with col3:

    st.subheader("4. 👥 Sales by Segment")

    segment_data = filtered.groupby(
        "Segment", as_index=False
    )["Sales"].sum()

    fig4 = px.pie(
        segment_data,
        names="Segment",
        values="Sales",
        hole=0.4,
        title="Customer Segment Analysis",
        template="plotly_dark"
    )

    fig4.update_layout(
        paper_bgcolor="#17243A"
    )

    st.plotly_chart(fig4, use_container_width=True)


with col4:

    st.subheader("5. 🏆 Top 10 Products")

    top_products = (
        filtered.groupby("Product Name", as_index=False)["Sales"]
        .sum()
        .nlargest(10, "Sales")
        .sort_values("Sales")
    )

    fig5 = px.bar(
        top_products,
        x="Sales",
        y="Product Name",
        orientation="h",
        color="Sales",
        title="Top 10 Products by Sales",
        template="plotly_dark"
    )

    fig5.update_layout(
        plot_bgcolor="#17243A",
        paper_bgcolor="#17243A"
    )

    st.plotly_chart(fig5, use_container_width=True)


# ==========================================
# CHART 6 - SALES VS PROFIT
# ==========================================

st.subheader("6. 🔍 Sales vs Profit Analysis")

fig6 = px.scatter(
    filtered,
    x="Sales",
    y="Profit",
    color="Category",
    size="Quantity",
    hover_data=["Product Name", "Region"],
    title="Relationship Between Sales and Profit",
    template="plotly_dark"
)

fig6.update_layout(
    plot_bgcolor="#17243A",
    paper_bgcolor="#17243A"
)

st.plotly_chart(fig6, use_container_width=True)


# ==========================================
# CHART 7 - SALES BY SUB-CATEGORY
# ==========================================

st.subheader("7. 📦 Sales by Sub-Category")

sub_data = filtered.groupby(
    "Sub-Category", as_index=False
)["Sales"].sum().sort_values("Sales", ascending=False)

fig7 = px.bar(
    sub_data,
    x="Sub-Category",
    y="Sales",
    color="Sales",
    title="Sales Performance by Sub-Category",
    template="plotly_dark"
)

fig7.update_layout(
    plot_bgcolor="#17243A",
    paper_bgcolor="#17243A"
)

st.plotly_chart(fig7, use_container_width=True)


# ==========================================
# CHART 8 - PROFIT BY REGION
# ==========================================

st.subheader("8. 💹 Profit by Region")

profit_region = filtered.groupby(
    "Region", as_index=False
)["Profit"].sum()

fig8 = px.bar(
    profit_region,
    x="Region",
    y="Profit",
    color="Region",
    title="Profit Analysis by Region",
    template="plotly_dark"
)

fig8.update_layout(
    plot_bgcolor="#17243A",
    paper_bgcolor="#17243A"
)

st.plotly_chart(fig8, use_container_width=True)


# ==========================================
# CHART 9 - SALES BY SHIP MODE
# ==========================================

st.subheader("9. 🚚 Sales by Ship Mode")

ship_data = filtered.groupby(
    "Ship Mode", as_index=False
)["Sales"].sum()

fig9 = px.pie(
    ship_data,
    names="Ship Mode",
    values="Sales",
    hole=0.45,
    title="Sales Distribution by Shipping Method",
    template="plotly_dark"
)

fig9.update_layout(
    paper_bgcolor="#17243A"
)

st.plotly_chart(fig9, use_container_width=True)


# ==========================================
# CHART 10 - MONTHLY PROFIT TREND
# ==========================================

st.subheader("10. 💰 Monthly Profit Trend")

monthly_profit = (
    filtered.groupby("Month", as_index=False)["Profit"]
    .sum()
    .sort_values("Month")
)

fig10 = px.line(
    monthly_profit,
    x="Month",
    y="Profit",
    markers=True,
    title="Monthly Profit Performance",
    template="plotly_dark"
)

fig10.update_traces(
    line=dict(width=3),
    marker=dict(size=8)
)

fig10.update_layout(
    hovermode="x unified",
    plot_bgcolor="#17243A",
    paper_bgcolor="#17243A"
)

st.plotly_chart(fig10, use_container_width=True)


# ==========================================
# COMPLETE DATASET - LAST SECTION
# ==========================================

st.divider()

st.subheader("📋 Complete Dataset")

st.write(f"Total Records: {len(filtered):,}")

st.dataframe(
    filtered,
    use_container_width=True,
    height=500
)


# ==========================================
# DOWNLOAD DATASET
# ==========================================

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Dataset",
    data=csv,
    file_name="Global_Superstore_Filtered.csv",
    mime="text/csv",
    use_container_width=True
)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#8293AE; padding:15px;">
        🌎 Global Superstore Analytics Dashboard
        <br>
        Business Intelligence | Data Analytics | Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
