
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Global Superstore Dashboard", layout="wide")

st.title("Global Superstore Sales Dashboard")

# Load dataset
df = pd.read_csv("Global_Superstore_Cleaned.csv")

# Sidebar
st.sidebar.header("Dashboard Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=df["Region"].unique()
)

filtered_df = df[df["Region"].isin(regions)]

# KPIs
col1, col2, col3 = st.columns(3)

col1.metric("Total Sales", f"${filtered_df['Sales'].sum():,.2f}")
col2.metric("Total Profit", f"${filtered_df['Profit'].sum():,.2f}")
col3.metric("Total Orders", filtered_df["Order ID"].nunique())

# Sales by Region
st.subheader("Sales by Region")

fig = px.bar(
    filtered_df,
    x="Region",
    y="Sales",
    color="Region",
    title="Sales Distribution by Region"
)

st.plotly_chart(fig, use_container_width=True)

# Data Table
st.subheader("Dataset Preview")
st.dataframe(filtered_df.head(100))
