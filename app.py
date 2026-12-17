import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Page Config
st.set_page_config(
    page_title="Amazon India Sales Analytics Dashboard",
    page_icon="📦",
    layout="wide"
)

# Custom CSS (Amazon Theme)
st.markdown("""
    <style>
    .main {background-color: #F3F4F6;}
    .stMetric {
        background-color: #FFFFFF;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #FF9900;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    h1, h2, h3 {color: #232F3E;}
    </style>
""", unsafe_allow_html=True)

# Function to generate realistic sample Amazon India data
@st.cache_data
def load_sample_data():
    np.random.seed(42)
    n = 1500
    dates = pd.date_range(start="2025-01-01", end="2025-12-31", periods=n)
    categories = ["Electronics", "Fashion", "Home & Kitchen", "Beauty", "Books", "Grocery"]
    products = {
        "Electronics": ["Smartphone", "Wireless Earbuds", "Laptop", "Smartwatch"],
        "Fashion": ["Men's Kurta", "Running Shoes", "Saree", "Denim Jeans"],
        "Home & Kitchen": ["Mixer Grinder", "Air Fryer", "Bedsheet Set", "Water Bottle"],
        "Beauty": ["Face Serum", "Sunscreen", "Perfume", "Trimmer"],
        "Books": ["Fiction Novel", "Exam Prep Guide", "Self-Help Book", "Tech Manual"],
        "Grocery": ["Almonds 1kg", "Green Tea", "Olive Oil", "Coffee Powder"]
    }
    states = ["Maharashtra", "Karnataka", "Delhi NCR", "Uttar Pradesh", "Tamil Nadu", "Gujarat", "West Bengal", "Telangana", "Rajasthan", "Kerala"]
    statuses = ["Delivered", "Delivered", "Delivered", "Delivered", "Shipped", "Cancelled", "Returned"]
    payments = ["UPI", "UPI", "COD", "COD", "Credit Card", "Debit Card", "Net Banking"]
    fulfillments = ["Amazon (FBA)", "Amazon (FBA)", "Merchant (Easy Ship)"]

    rows = []
    for i in range(n):
        cat = np.random.choice(categories, p=[0.28, 0.22, 0.18, 0.12, 0.10, 0.10])
        prod = np.random.choice(products[cat])
        qty = np.random.randint(1, 4)
        base_price = {"Electronics": 8500, "Fashion": 1200, "Home & Kitchen": 2200, "Beauty": 700, "Books": 450, "Grocery": 650}[cat]
        sales = round(base_price * qty * np.random.uniform(0.7, 1.4), 2)
        margin = np.random.uniform(0.08, 0.28)
        profit = round(sales * margin, 2)
        status = np.random.choice(statuses)
        if status in ["Cancelled", "Returned"]:
            profit = round(-sales * 0.05, 2)
        rows.append({
            "Order ID": f"AMZ-{10000+i}",
            "Date": dates[i],
            "Month": dates[i].strftime("%b %Y"),
            "Category": cat,
            "Product": prod,
            "Qty": qty,
            "Sales": sales,
            "Profit": profit,
            "Status": status,
            "Payment Method": np.random.choice(payments),
            "Fulfillment": np.random.choice(fulfillments),
            "State": np.random.choice(states, p=[0.20, 0.16, 0.14, 0.12, 0.10, 0.08, 0.06, 0.06, 0.04, 0.04])
        })
    return pd.DataFrame(rows)

# Sidebar
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg", width=150)
st.sidebar.title("Filters & Data")

uploaded_file = st.sidebar.file_uploader("Upload Amazon CSV Dataset (Optional)", type=["csv"])
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.sidebar.success("Custom CSV loaded!")
else:
    df = load_sample_data()
    st.sidebar.info("Using sample Amazon India dataset.")

# Ensure Date column is datetime
if "Date" in df.columns:
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Month_Year"] = df["Date"].dt.to_period("M").astype(str)

# Interactive Filters
selected_category = st.sidebar.multiselect("Select Category", options=df["Category"].unique(), default=df["Category"].unique())
selected_state = st.sidebar.multiselect("Select State", options=df["State"].unique(), default=df["State"].unique())
selected_fulfillment = st.sidebar.multiselect("Select Fulfillment", options=df["Fulfillment"].unique(), default=df["Fulfillment"].unique())

filtered_df = df[
    (df["Category"].isin(selected_category)) &
    (df["State"].isin(selected_state)) &
    (df["Fulfillment"].isin(selected_fulfillment))
]

# Header
st.title("Amazon India Sales Analytics Dashboard")
st.caption("Interactive management dashboard for sales, profit, orders, payments, fulfillment, and geographic performance.")

# KPI Calculations
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
total_orders = filtered_df["Order ID"].nunique()
cancelled_orders = filtered_df[filtered_df["Status"] == "Cancelled"]["Order ID"].nunique()
cancel_rate = (cancelled_orders / total_orders * 100) if total_orders > 0 else 0

# KPI Cards Row
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Sales", f"₹{total_sales/1e5:,.2f} L")
col2.metric("Total Profit", f"₹{total_profit/1e5:,.2f} L")
col3.metric("Profit Margin", f"{profit_margin:.1f}%")
col4.metric("Total Orders", f"{total_orders:,}")
col5.metric("Cancellation Rate", f"{cancel_rate:.1f}%")

st.markdown("---")

# Tabs Layout
tab1, tab2, tab3 = st.tabs(["📊 Executive Overview", "🛍️ Products & Payments", "🗺️ Geographic Performance"])

with tab1:
    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("Monthly Sales & Profit Trend")
        monthly = filtered_df.groupby("Month_Year", as_index=False)[["Sales", "Profit"]].sum().sort_values("Month_Year")
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(x=monthly["Month_Year"], y=monthly["Sales"], name="Sales (₹)", mode="lines+markers", line=dict(color="#FF9900", width=3)))
        fig_trend.add_trace(go.Scatter(x=monthly["Month_Year"], y=monthly["Profit"], name="Profit (₹)", mode="lines+markers", line=dict(color="#146EB4", width=3)))
        fig_trend.update_layout(height=360, margin=dict(l=20, r=20, t=30, b=20), template="plotly_white")
        st.plotly_chart(fig_trend, use_container_width=True)

    with c2:
        st.subheader("Order Status Breakdown")
        status_counts = filtered_df["Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Orders"]
        fig_status = px.pie(status_counts, values="Orders", names="Status", hole=0.45,
                            color_discrete_sequence=["#232F3E", "#FF9900", "#146EB4", "#D13212"])
        fig_status.update_layout(height=360, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig_status, use_container_width=True)

    st.subheader("Category-wise Sales & Profit")
    cat_df = filtered_df.groupby("Category", as_index=False)[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False)
    fig_cat = px.bar(cat_df, x="Category", y=["Sales", "Profit"], barmode="group",
                     color_discrete_sequence=["#FF9900", "#232F3E"])
    fig_cat.update_layout(height=350, template="plotly_white")
    st.plotly_chart(fig_cat, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Top 10 Products by Sales")
        prod_df = filtered_df.groupby("Product", as_index=False)["Sales"].sum().sort_values("Sales", ascending=True).tail(10)
        fig_prod = px.bar(prod_df, x="Sales", y="Product", orientation="h", color_discrete_sequence=["#146EB4"])
        fig_prod.update_layout(height=400, template="plotly_white")
        st.plotly_chart(fig_prod, use_container_width=True)

    with c2:
        st.subheader("Payment Methods Distribution")
        pay_df = filtered_df["Payment Method"].value_counts().reset_index()
        pay_df.columns = ["Payment Method", "Orders"]
        fig_pay = px.pie(pay_df, values="Orders", names="Payment Method", hole=0.4,
                         color_discrete_sequence=px.colors.qualitative.Set2)
        fig_pay.update_layout(height=400)
        st.plotly_chart(fig_pay, use_container_width=True)

    st.subheader("Fulfillment Comparison (FBA vs. Merchant)")
    ful_df = filtered_df.groupby("Fulfillment", as_index=False).agg(
        Orders=("Order ID", "nunique"),
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
    fig_ful = px.bar(ful_df, x="Fulfillment", y=["Sales", "Profit"], barmode="group",
                     color_discrete_sequence=["#FF9900", "#146EB4"])
    fig_ful.update_layout(height=350, template="plotly_white")
    st.plotly_chart(fig_ful, use_container_width=True)

with tab3:
    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("State-wise Sales Performance")
        state_df = filtered_df.groupby("State", as_index=False).agg(
            Orders=("Order ID", "nunique"),
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        ).sort_values("Sales", ascending=False)
        fig_state = px.bar(state_df, x="State", y="Sales", color="Profit",
                           color_continuous_scale="Blues", text_auto=".2s")
        fig_state.update_layout(height=400, template="plotly_white")
        st.plotly_chart(fig_state, use_container_width=True)

    with c2:
        st.subheader("Key Business Insights")
        top_cat = cat_df.iloc[0]["Category"] if len(cat_df) > 0 else "N/A"
        top_state = state_df.iloc[0]["State"] if len(state_df) > 0 else "N/A"
        top_pay = pay_df.iloc[0]["Payment Method"] if len(pay_df) > 0 else "N/A"
        st.success(f"**Top Category:** {top_cat} drives the highest revenue.")
        st.info(f"**Top Region:** {top_state} leads in total sales volume.")
        st.warning(f"**Preferred Payment:** {top_pay} is the most used payment method.")

    st.subheader("State Performance Table")
    st.dataframe(state_df.style.format({"Sales": "₹{:,.2f}", "Profit": "₹{:,.2f}"}), use_container_width=True)
