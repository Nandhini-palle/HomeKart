
# ==========================================
# HOMEKART - BUSINESS ANALYTICS DASHBOARD
# ==========================================

import sys
import subprocess

from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st
import plotly.express as px


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="HomeKart Analytics",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "output"

SALES_SCRIPT = BASE_DIR / "sales.py"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# DASHBOARD STYLING
# ==========================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #f5f8f5;
        color: #183b2b;
    }

    [data-testid="stSidebar"] {
        background-color: #e6f2e9;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #d5e6da;
    }

    h1, h2, h3 {
        color: #175c42;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# LOAD CSV REPORTS
# ==========================================

def load_report(filename):

    path = OUTPUT_DIR / filename

    if not path.exists():

        return pd.DataFrame()

    try:

        return pd.read_csv(path)

    except (
        pd.errors.EmptyDataError,
        OSError
    ):

        return pd.DataFrame()


# ==========================================
# FORMAT INDIAN CURRENCY
# ==========================================

def currency(value):

    try:

        if pd.isna(value):

            return "₹0.00"

        return f"₹{float(value):,.2f}"

    except (ValueError, TypeError):

        return "₹0.00"


# ==========================================
# DOWNLOAD REPORT
# ==========================================

def download_report(df, filename):

    if not df.empty:

        st.download_button(

            label="Download CSV Report",

            data=df.to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name=filename,

            mime="text/csv",

            key=f"download_{filename}"

        )


# ==========================================
# REFRESH PYSPARK ANALYTICS
# ==========================================

def refresh_analytics():

    with st.spinner(
        "Processing MySQL data using PySpark..."
    ):

        try:

            result = subprocess.run(

                [
                    sys.executable,
                    str(SALES_SCRIPT)
                ],

                cwd=str(BASE_DIR),

                capture_output=True,

                text=True,

                encoding="utf-8",

                errors="replace",

                timeout=600

            )

            if result.returncode == 0:

                st.success(
                    "Analytics refreshed successfully."
                )

                st.session_state[
                    "refresh_failed"
                ] = False

            else:

                st.session_state[
                    "refresh_failed"
                ] = True

                st.error(
                    "Analytics execution failed."
                )

                st.code(
                    result.stderr
                    or result.stdout
                )

        except subprocess.TimeoutExpired:

            st.session_state[
                "refresh_failed"
            ] = True

            st.error(
                "Analytics execution timed out."
            )

        except Exception as error:

            st.session_state[
                "refresh_failed"
            ] = True

            st.error(str(error))


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🛍️ HomeKart")

st.sidebar.caption(
    "Business Intelligence Dashboard"
)

page = st.sidebar.radio(

    "Analytics Navigation",

    [

        "Overview",

        "Product Analytics",

        "Category Analytics",

        "Seller Performance",

        "Monthly Revenue",

        "Customer Analytics",

        "Inventory Analytics",

        "Payment Analytics",

        "Discount Analytics"

    ]

)

st.sidebar.divider()

if st.sidebar.button(

    "🔄 Refresh Analytics",

    use_container_width=True

):

    refresh_analytics()


summary_path = OUTPUT_DIR / "sales_summary.csv"

if summary_path.exists():

    updated = datetime.fromtimestamp(
        summary_path.stat().st_mtime
    )

    st.sidebar.caption(

        "Summary generated: "

        + updated.strftime(
            "%d-%m-%Y %H:%M:%S"
        )

    )

st.sidebar.markdown(

    "[Open HomeKart Shopping App]"
    "(http://127.0.0.1:5000)"

)

st.sidebar.divider()

st.sidebar.caption(
    "Developed by Palle Nandhini"
)


# ==========================================
# LOAD ANALYTICS DATA
# ==========================================

summary = load_report(
    "sales_summary.csv"
)

products = load_report(
    "top_products.csv"
)

categories = load_report(
    "category_sales.csv"
)

sellers = load_report(
    "seller_performance.csv"
)

monthly = load_report(
    "monthly_sales.csv"
)

customers = load_report(
    "customer_analytics.csv"
)

inventory = load_report(
    "low_stock_products.csv"
)

payments = load_report(
    "payment_analytics.csv"
)

discounts = load_report(
    "discount_analytics.csv"
)


# ==========================================
# DASHBOARD HEADER
# ==========================================

st.title("🛍️ HomeKart Business Analytics")

st.caption(
    "Supporting homemakers and small "
    "businesses through data-driven insights"
)

if st.session_state.get(
    "refresh_failed", False
):

    st.warning(
        "The last refresh failed. Reports may "
        "contain older or partially updated data."
    )

if summary.empty:

    st.warning(
        "Sales summary is not available. "
        "Run analytics/sales.py or click "
        "Refresh Analytics in the sidebar."
    )


# ==========================================
# 1. OVERVIEW
# ==========================================

if page == "Overview":

    st.header("Business Overview")

    if not summary.empty:

        row = summary.iloc[0]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(

            "Total Orders",

            int(row.get("total_orders", 0))

        )

        col2.metric(

            "Paid Orders",

            int(row.get("paid_orders", 0))

        )

        col3.metric(

            "Paid Revenue",

            currency(
                row.get("paid_revenue", 0)
            )

        )

        col4.metric(

            "Low Stock Products",

            len(inventory)
            if (OUTPUT_DIR /
                "low_stock_products.csv").exists()
            else "Unavailable"

        )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Category Revenue")

        if not categories.empty:

            fig = px.bar(

                categories,

                x="category_name",

                y="total_revenue",

                color="category_name",

                labels={

                    "category_name": "Category",

                    "total_revenue": "Revenue (₹)"

                }

            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "No paid category sales available."
            )

    with right:

        st.subheader("Monthly Revenue")

        if not monthly.empty:

            fig = px.line(

                monthly,

                x="month",

                y="total_revenue",

                markers=True

            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "No paid monthly sales available."
            )

    st.subheader("Top Selling Products")

    if not products.empty:

        st.dataframe(

            products.head(10),

            use_container_width=True,

            hide_index=True

        )

    else:

        st.info(
            "No paid product sales available."
        )


# ==========================================
# 2. PRODUCT ANALYTICS
# ==========================================

elif page == "Product Analytics":

    st.header("📦 Product Performance")

    if not products.empty:

        top_n = st.slider(

            "Number of products",

            min_value=1,

            max_value=max(2, len(products)),

            value=min(10, len(products))

        )

        top = products.sort_values(

            "units_sold",

            ascending=False

        ).head(top_n)

        fig = px.bar(

            top,

            x="units_sold",

            y="product_name",

            orientation="h",

            color="total_revenue",

            title="Top Selling Products"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            products,
            use_container_width=True,
            hide_index=True
        )

        download_report(
            products,
            "top_products.csv"
        )

    else:

        st.info("No paid product sales available.")


# ==========================================
# 3. CATEGORY ANALYTICS
# ==========================================

elif page == "Category Analytics":

    st.header("📊 Category Performance")

    if not categories.empty:

        fig = px.pie(

            categories,

            names="category_name",

            values="total_revenue",

            hole=0.4,

            title="Category Revenue Distribution"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            categories,
            use_container_width=True,
            hide_index=True
        )

        download_report(
            categories,
            "category_sales.csv"
        )

    else:

        st.info("No paid category sales available.")


# ==========================================
# 4. SELLER PERFORMANCE
# ==========================================

elif page == "Seller Performance":

    st.header("🏪 Seller Performance")

    if not sellers.empty:

        selected = st.multiselect(

            "Select businesses",

            sellers["brand_name"]
            .dropna()
            .unique()
            .tolist(),

            default=sellers["brand_name"]
            .dropna()
            .unique()
            .tolist()

        )

        filtered = sellers[

            sellers["brand_name"].isin(selected)

        ]

        fig = px.bar(

            filtered,

            x="brand_name",

            y="total_revenue",

            color="brand_name",

            title="Seller-wise Revenue"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        download_report(
            filtered,
            "seller_performance.csv"
        )

    else:

        st.info("No paid seller sales available.")


# ==========================================
# 5. MONTHLY REVENUE
# ==========================================

elif page == "Monthly Revenue":

    st.header("📈 Monthly Revenue Trends")

    if not monthly.empty:

        monthly = monthly.sort_values("month")

        fig = px.line(

            monthly,

            x="month",

            y="total_revenue",

            markers=True,

            title="Monthly Paid Revenue"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            monthly,
            use_container_width=True,
            hide_index=True
        )

        download_report(
            monthly,
            "monthly_sales.csv"
        )

    else:

        st.info("No paid monthly sales available.")


# ==========================================
# 6. CUSTOMER ANALYTICS
# ==========================================

elif page == "Customer Analytics":

    st.header("👥 Customer Purchase Analytics")

    if not customers.empty:

        col1, col2 = st.columns(2)

        col1.metric(

            "Paying Customers",

            len(customers)

        )

        repeat = customers[

            customers["total_orders"] > 1

        ]

        col2.metric(

            "Repeat Paying Customers",

            len(repeat)

        )

        st.dataframe(
            customers,
            use_container_width=True,
            hide_index=True
        )

        download_report(
            customers,
            "customer_analytics.csv"
        )

    else:

        st.info(
            "No paid customer purchases available."
        )


# ==========================================
# 7. INVENTORY ANALYTICS
# ==========================================

elif page == "Inventory Analytics":

    st.header("📦 Inventory and Stock Alerts")

    if not inventory.empty:

        st.warning(

            f"{len(inventory)} products have "

            "10 or fewer units in stock."

        )

        fig = px.bar(

            inventory,

            x="product_name",

            y="stock_quantity",

            color="brand_name",

            title="Low Stock Products"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            inventory,
            use_container_width=True,
            hide_index=True
        )

        download_report(
            inventory,
            "low_stock_products.csv"
        )

    elif (
        OUTPUT_DIR / "low_stock_products.csv"
    ).exists():

        st.success(
            "No low-stock products in the report."
        )

    else:

        st.info(
            "Inventory report is not available."
        )


# ==========================================
# 8. PAYMENT ANALYTICS
# ==========================================

elif page == "Payment Analytics":

    st.header("💳 Payment Analytics")

    st.caption(

        "Order payment statuses. Pending order "

        "values are not collected revenue."

    )

    if not payments.empty:

        fig = px.bar(

            payments,

            x="payment_method",

            y="total_orders",

            color="payment_status",

            barmode="group",

            title="Payment Method and Status"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            payments,
            use_container_width=True,
            hide_index=True
        )

        download_report(
            payments,
            "payment_analytics.csv"
        )

    else:

        st.info("No order payment records available.")


# ==========================================
# 9. DISCOUNT ANALYTICS
# ==========================================

elif page == "Discount Analytics":

    st.header("🏷️ Discount Performance")

    if not discounts.empty:

        st.metric(

            "Total Discounts on Paid Orders",

            currency(

                discounts["total_discount"].sum()

            )

        )

        fig = px.bar(

            discounts,

            x="category_name",

            y="total_discount",

            color="category_name",

            title="Category-wise Discounts"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            discounts,
            use_container_width=True,
            hide_index=True
        )

        download_report(
            discounts,
            "discount_analytics.csv"
        )

    else:

        st.info(
            "No paid-order discount data available."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(

    "HomeKart Analytics | Python | MySQL | "

    "PySpark | Streamlit | Developed by "

    "Palle Nandhini"

)

