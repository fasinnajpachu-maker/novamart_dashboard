import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import matplotlib.pyplot as plt

# -----------------------------
# Title
# -----------------------------
st.title("NovaMart Dashboard - Mohammed Minshan")

# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    return pd.read_csv("C:\\Users\\minsh\\Desktop\\OJT 2 sem\\OJT_SEM_2_FINAL_EXAM\\Project2_NovaMart_Streamlit\\data\\novamart_clean.csv")

df = load_data()

# Convert order date
df["order_date"] = pd.to_datetime(df["order_date"])

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.header("Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    df["region_y"].unique(),
    default=df["region_y"].unique()
)

months = sorted(df["order_month"].unique())

month_range = st.sidebar.select_slider(
    "Select Month Range",
    options=months,
    value=(months[0], months[-1])
)

# Filter Region
df = df[df["region_y"].isin(regions)]

# Filter Month
start = months.index(month_range[0])
end = months.index(month_range[1])

selected_months = months[start:end+1]

df = df[df["order_month"].isin(selected_months)]

# -----------------------------
# KPI Cards
# -----------------------------
c1,c2,c3 = st.columns(3)

c1.metric("Total Sales",f"${df['sales'].sum():,.2f}")
c2.metric("Total Profit",f"${df['profit'].sum():,.2f}")
c3.metric("Regions Covered",df["region_y"].nunique())

# -----------------------------
# Chart 1
# Sales by Region
# -----------------------------
st.subheader("Sales by Region")

sales_region = df.groupby("region_y")["sales"].sum()

st.bar_chart(sales_region)

# -----------------------------
# Chart 2
# Monthly Sales by Region
# -----------------------------
st.subheader("Monthly Sales Trend")

monthly = df.groupby(["order_month","region_y"])["sales"].sum().reset_index()

fig = px.line(
    monthly,
    x="order_month",
    y="sales",
    color="region_y",
    markers=True
)

st.plotly_chart(fig,use_container_width=True)

# -----------------------------
# Chart 3
# Area Chart
# -----------------------------
st.subheader("Cumulative Sales")

cum = df.groupby("order_month")["sales"].sum().cumsum()

st.area_chart(cum)

# -----------------------------
# Chart 4
# Profit by Region (Matplotlib)
# -----------------------------
st.subheader("Profit by Region")

profit = df.groupby("region_y")["profit"].sum()

fig2,ax=plt.subplots()

ax.bar(profit.index,profit.values)

plt.xticks(rotation=45)

st.pyplot(fig2)

# -----------------------------
# Pivot Table
# -----------------------------
st.subheader("Region x Category Sales")

pivot = pd.pivot_table(
    df,
    values="sales",
    index="region_y",
    columns="category_y",
    aggfunc="sum"
)

st.dataframe(pivot)

# -----------------------------
# NumPy Alert
# -----------------------------
st.subheader("Growth Alert")

monthly_sales = df.groupby(["region_y","order_month"])["sales"].sum().reset_index()

monthly_sales["growth"] = monthly_sales.groupby("region_y")["sales"].pct_change()*100

drop = monthly_sales[monthly_sales["growth"]<0]

if len(drop)>0:
    st.warning("Some regions have negative month-to-month growth.")
else:
    st.success("No negative monthly growth found.")

# -----------------------------
# Download
# -----------------------------
st.download_button(
    "Download Filtered Data",
    df.to_csv(index=False),
    file_name="filtered_data.csv",
    mime="text/csv"
)