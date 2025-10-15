import streamlit as st
import pandas as pd
import plotly.express as px
import datetime as dt

# =====================
# PAGE CONFIG
# =====================
st.set_page_config(
    page_title="Advanced Sales Storytelling Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================
# LOAD DATA
# =====================
@st.cache_data
def load_data():
    df = pd.read_csv("sample_sales_data.csv")
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df["Ship_Date"] = pd.to_datetime(df["Ship_Date"])
    return df

df = load_data()

# =====================
# SIDEBAR FILTERS
# =====================
st.sidebar.header("🔍 Filter Your Story")

regions = st.sidebar.multiselect("Select Region(s)", df["Region"].unique(), default=df["Region"].unique())
categories = st.sidebar.multiselect("Select Category", df["Category"].unique(), default=df["Category"].unique())

min_date, max_date = df["Order_Date"].min(), df["Order_Date"].max()
date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])

filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Order_Date"].between(pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])))
]

# =====================
# STORY HEADER
# =====================
st.title("📊 Advanced Sales Storytelling Dashboard")
st.markdown("### Transforming sales data into actionable business insights — with storytelling context.")

# =====================
# KPIs
# =====================
col1, col2, col3, col4 = st.columns(4)
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
avg_discount = filtered_df["Discount"].mean() * 100
avg_order_value = filtered_df["Sales"].mean()

col1.metric("💰 Total Sales", f"${total_sales:,.0f}")
col2.metric("🏆 Total Profit", f"${total_profit:,.0f}")
col3.metric("💸 Avg Discount", f"{avg_discount:.2f}%")
col4.metric("📦 Avg Order Value", f"${avg_order_value:,.0f}")

st.markdown("---")

# =====================
# STORY SECTION 1: Sales Trend
# =====================
st.subheader("1️⃣ Sales Trend Over Time")

sales_trend = (
    filtered_df.groupby(pd.Grouper(key="Order_Date", freq="M"))["Sales"]
    .sum()
    .reset_index()
)

fig1 = px.line(
    sales_trend, x="Order_Date", y="Sales",
    markers=True,
    title="Monthly Sales Trend",
    template="plotly_white"
)
st.plotly_chart(fig1, use_container_width=True)

# STORYTELLING INSIGHT
sales_change = (sales_trend["Sales"].iloc[-1] - sales_trend["Sales"].iloc[0]) / sales_trend["Sales"].iloc[0] * 100
if sales_change > 0:
    st.success(f"📈 Sales grew by **{sales_change:.1f}%** during the selected period, indicating positive momentum.")
else:
    st.warning(f"📉 Sales dropped by **{abs(sales_change):.1f}%**, suggesting a need to revisit marketing or pricing strategies.")

st.markdown("---")

# =====================
# STORY SECTION 2: Profit vs Discount
# =====================
st.subheader("2️⃣ Profit vs Discount Relationship")

fig2 = px.scatter(
    filtered_df,
    x="Discount",
    y="Profit",
    color="Category",
    hover_data=["Product_Name", "Region"],
    trendline="ols",
    template="plotly_white",
    title="Discount Impact on Profit"
)
st.plotly_chart(fig2, use_container_width=True)

if filtered_df["Discount"].corr(filtered_df["Profit"]) < 0:
    st.info("💡 Higher discounts generally correlate with **lower profit margins**, implying discount optimization could improve profitability.")
else:
    st.info("💡 Discounts seem to **boost profits**, possibly through increased volume or customer engagement.")

st.markdown("---")

# =====================
# STORY SECTION 3: Top Products
# =====================
st.subheader("3️⃣ Top 5 Products by Sales")

top_products = (
    filtered_df.groupby("Product_Name")[["Sales", "Profit"]]
    .sum()
    .sort_values("Sales", ascending=False)
    .head(5)
    .reset_index()
)

fig3 = px.bar(
    top_products,
    x="Product_Name",
    y="Sales",
    text="Profit",
    color="Sales",
    color_continuous_scale="Blues",
    template="plotly_white",
    title="Top Performing Products"
)
st.plotly_chart(fig3, use_container_width=True)

best_product = top_products.iloc[0]["Product_Name"]
st.success(f"🏅 **{best_product}** leads in sales — consider allocating more inventory or marketing budget to this product.")

st.markdown("---")

# =====================
# STORY SECTION 4: Category and Region Analysis
# =====================
st.subheader("4️⃣ Category & Regional Performance")

col5, col6 = st.columns(2)

with col5:
    category_sales = filtered_df.groupby("Category")["Sales"].sum().reset_index()
    fig4 = px.pie(category_sales, names="Category", values="Sales", title="Category-wise Sales Share", template="plotly_white")
    st.plotly_chart(fig4, use_container_width=True)

with col6:
    region_profit = filtered_df.groupby("Region")["Profit"].sum().reset_index()
    fig5 = px.bar(region_profit, x="Region", y="Profit", color="Profit", template="plotly_white", title="Profit by Region")
    st.plotly_chart(fig5, use_container_width=True)

top_region = region_profit.loc[region_profit["Profit"].idxmax(), "Region"]
st.info(f"🌍 The **{top_region}** region is the most profitable — explore expanding operations or campaigns there.")

st.markdown("---")

# =====================
# CONCLUSION / ACTION INSIGHTS
# =====================
st.subheader("🧭 Final Insights & Next Steps")
st.markdown("""
**Summary of Key Insights:**
- 📈 Sales trend analysis reveals performance over time and highlights momentum.
- 💸 Discounts influence profitability — careful optimization can maximize margins.
- 🏆 Top products drive major revenue; they deserve strategic marketing support.
- 🌍 Regional and category insights can inform territory-specific planning.

**Actionable Next Steps:**
- Review discount strategies for underperforming categories.  
- Invest in marketing for high-performing products and regions.  
- Plan inventory based on regional sales insights.  
- Track future data to validate the effectiveness of changes.
""")

st.success("🎯 Data storytelling complete — insights transformed into strategy!")
