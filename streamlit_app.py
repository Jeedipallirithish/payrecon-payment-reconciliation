

import streamlit as st
import pandas as pd
import requests
import os
# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

API_URL = os.getenv("API_URL", "http://127.0.0.1:8080").rstrip("/")

st.set_page_config(
    page_title="PayRecon | Payment Intelligence",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0b1120;
        color: #e5e7eb;
    }

    [data-testid="stSidebar"] {
        background-color: #111c30;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #17243a, #1e293b);
        border: 1px solid #334155;
        padding: 18px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #94a3b8;
    }

    div[data-testid="stMetricValue"] {
        color: #f8fafc;
    }

    h1, h2, h3 {
        color: #f8fafc !important;
    }

    .subtitle {
        color: #94a3b8;
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# API SERVICE
# --------------------------------------------------

@st.cache_data(ttl=20)
def get_api(endpoint, params=None):
    try:
        response = requests.get(
            API_URL + endpoint,
            params=params,
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {"api_error": str(error)}


def show_error(data):
    if data and "api_error" in data:
        st.error(data["api_error"])
        return True
    return False


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.title("💳 PayRecon")
    st.caption("PAYMENT INTELLIGENCE PLATFORM")
    st.divider()

    st.markdown("### Navigation")

    selected_page = st.radio(
        "Select Module",
        [
            "📊 Executive Overview",
            "🛒 Orders Management",
            "💳 Payments Management",
            "🚨 Exception Monitoring",
            "🔄 Reconciliation"
        ],
        label_visibility="collapsed",
        key="main_navigation"
    )

    st.divider()

    st.markdown("### Backend Connection")

    health = get_api("/health")

    if health and not show_error(health):
        st.success("Backend Connected")
    else:
        st.error("Backend Disconnected")

    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    st.caption("Pilgrim AI Intern Challenge")


# --------------------------------------------------
# LOAD DASHBOARD DATA
# --------------------------------------------------

dashboard = get_api("/api/dashboard/summary")
payment_summary = get_api("/api/payments/summary")
exception_summary = get_api("/api/exceptions/summary")
reconciliation = get_api("/api/reconciliation/summary")


# --------------------------------------------------
# PAGE 1: EXECUTIVE OVERVIEW
# --------------------------------------------------

if selected_page == "📊 Executive Overview":

    st.title("Payment Operations Dashboard")

    st.markdown(
        '<p class="subtitle">Monitor payments, settlements, refunds, '
        'webhooks and reconciliation exceptions in one place.</p>',
        unsafe_allow_html=True
    )

    if dashboard and not show_error(dashboard):

        db = dashboard.get("database_summary", {})

        st.subheader("Executive Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Orders", f'{db.get("orders", 0):,}')
        c2.metric("Total Payments", f'{db.get("payments", 0):,}')
        c3.metric("Settlements", f'{db.get("settlements", 0):,}')
        c4.metric("Refunds", f'{db.get("refunds", 0):,}')

        c5, c6, c7, c8 = st.columns(4)

        c5.metric("Chargebacks", f'{db.get("chargebacks", 0):,}')
        c6.metric("COD Remittances", f'{db.get("cod_remittances", 0):,}')
        c7.metric("Bank Transactions", f'{db.get("bank_transactions", 0):,}')
        c8.metric("Webhook Events", f'{db.get("webhook_events", 0):,}')

    st.divider()

    if payment_summary and not show_error(payment_summary):

        if exception_summary and not show_error(exception_summary):

            st.subheader("Financial Snapshot")

            a, b, c = st.columns(3)

            a.metric(
                "Processed Payment Value",
                f'₹{payment_summary.get("total_amount_rupees", 0):,.2f}'
            )

            b.metric(
                "Total Exceptions",
                exception_summary.get("total_exceptions", 0)
            )

            c.metric(
                "Flagged Exception Amount",
                f'₹{exception_summary.get("total_amount_rupees", 0):,.2f}'
            )

            st.caption(
                "Flagged amounts are reconciliation exceptions, "
                "not necessarily confirmed financial losses."
            )

    st.divider()

    st.subheader("Gateway Performance")

    if payment_summary and not show_error(payment_summary):

        gateway_data = pd.DataFrame(
            payment_summary.get("gateway_summary", [])
        )

        if not gateway_data.empty:
            st.bar_chart(
                gateway_data.set_index("gateway")["amount_rupees"],
                y_label="Amount (₹)"
            )

        st.subheader("Payment Status Distribution")

        status_data = pd.DataFrame(
            payment_summary.get("status_summary", [])
        )

        if not status_data.empty:
            st.dataframe(
                status_data,
                use_container_width=True,
                hide_index=True
            )

    if exception_summary and not show_error(exception_summary):

        st.subheader("Exception Analysis")

        issue_data = pd.DataFrame(
            exception_summary.get("by_issue_type", [])
        )

        if not issue_data.empty:

            st.bar_chart(
                issue_data.set_index("issue_type")["amount_rupees"],
                y_label="Exception Amount (₹)"
            )

            st.dataframe(
                issue_data,
                use_container_width=True,
                hide_index=True
            )


# --------------------------------------------------
# PAGE 2: ORDERS MANAGEMENT
# --------------------------------------------------

elif selected_page == "🛒 Orders Management":

    st.title("🛒 Orders Management")

    st.subheader("Order Records")

    col1, col2 = st.columns(2)

    with col1:
        order_skip = st.number_input(
            "Starting record",
            min_value=0,
            value=0,
            key="order_skip"
        )

    with col2:
        order_limit = st.selectbox(
            "Records per page",
            [10, 25, 50, 100, 200],
            index=2,
            key="order_limit"
        )

    order_data = get_api(
        "/api/orders",
        {"skip": order_skip, "limit": order_limit}
    )

    if order_data and not show_error(order_data):

        st.metric("Total Orders", order_data.get("total", 0))

        orders_df = pd.DataFrame(
            order_data.get("orders", [])
        )

        if not orders_df.empty:

            st.dataframe(
                orders_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Orders CSV",
                orders_df.to_csv(index=False).encode("utf-8"),
                "orders.csv",
                "text/csv"
            )

    st.divider()

    st.markdown("### Search Individual Order")

    order_id = st.text_input(
        "Enter Order ID",
        placeholder="Example: PG103041"
    )

    if st.button("Search Order", key="search_order") and order_id:

        order = get_api(f"/api/orders/{order_id}")

        if order and not show_error(order):

            st.success("Order found")
            st.json(order)

            linked_payments = get_api(
                f"/api/orders/{order_id}/payments"
            )

            if linked_payments and not show_error(linked_payments):

                st.markdown("#### Payments linked to this order")
                st.json(linked_payments)


# --------------------------------------------------
# PAGE 3: PAYMENTS MANAGEMENT
# --------------------------------------------------

elif selected_page == "💳 Payments Management":

    st.title("💳 Payments Management")

    if payment_summary and not show_error(payment_summary):

        st.metric(
            "Total Payment Value",
            f'₹{payment_summary.get("total_amount_rupees", 0):,.2f}'
        )

    st.divider()

    p1, p2 = st.columns(2)

    with p1:
        gateway_filter = st.selectbox(
            "Gateway",
            ["All", "razorpay", "cashfree"]
        )

    if gateway_filter == "razorpay":
        status_options = ["All", "captured", "failed"]

    elif gateway_filter == "cashfree":
        status_options = ["All", "SUCCESS", "FAILED"]

    else:
        status_options = [
            "All", "SUCCESS", "FAILED", "captured", "failed"
        ]

    with p2:
        status_filter = st.selectbox(
            "Payment Status",
            status_options
        )

    payment_params = {"skip": 0, "limit": 200}

    if gateway_filter != "All":
        payment_params["gateway"] = gateway_filter

    if status_filter != "All":
        payment_params["status"] = status_filter

    payment_data = get_api(
        "/api/payments",
        payment_params
    )

    if payment_data and not show_error(payment_data):

        st.caption(
            f'Total matching payments: {payment_data.get("total", 0)}'
        )

        payments_df = pd.DataFrame(
            payment_data.get("payments", [])
        )

        if not payments_df.empty:

            st.dataframe(
                payments_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Payments CSV",
                payments_df.to_csv(index=False).encode("utf-8"),
                "payments.csv",
                "text/csv"
            )

        else:
            st.info("No payments found for these filters.")

    st.divider()

    st.markdown("### Search Individual Payment")

    payment_id = st.text_input(
        "Enter Payment ID",
        placeholder="Enter gateway payment ID"
    )

    if st.button("Search Payment") and payment_id:

        payment = get_api(f"/api/payments/{payment_id}")

        if payment and not show_error(payment):

            st.success("Payment details retrieved")
            st.json(payment)


# --------------------------------------------------
# PAGE 4: EXCEPTION MONITORING
# --------------------------------------------------

elif selected_page == "🚨 Exception Monitoring":

    st.title("🚨 Reconciliation Exception Monitoring")

    if exception_summary and not show_error(exception_summary):

        x1, x2 = st.columns(2)

        x1.metric(
            "Total Exceptions",
            exception_summary.get("total_exceptions", 0)
        )

        x2.metric(
            "Flagged Amount",
            f'₹{exception_summary.get("total_amount_rupees", 0):,.2f}'
        )

        st.caption(
            "Flagged amounts require investigation and are not "
            "necessarily confirmed financial losses."
        )

        issue_data = pd.DataFrame(
            exception_summary.get("by_issue_type", [])
        )

        if not issue_data.empty:

            st.subheader("Exceptions by Issue Type")

            st.dataframe(
                issue_data,
                use_container_width=True,
                hide_index=True
            )

    st.divider()

    st.markdown("### Exception Records")

    exception_filter = st.text_input(
        "Filter by issue type",
        placeholder="Example: REFUND_FAILED"
    )

    exception_params = {"skip": 0, "limit": 200}

    if exception_filter.strip():
        exception_params["issue_type"] = exception_filter.strip()

    exception_data = get_api(
        "/api/exceptions",
        exception_params
    )

    if exception_data and not show_error(exception_data):

        exception_df = pd.DataFrame(
            exception_data.get("exceptions", [])
        )

        st.caption(
            f'Total exceptions: {exception_data.get("total", len(exception_df))}'
        )

        if not exception_df.empty:

            st.dataframe(
                exception_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Exceptions CSV",
                exception_df.to_csv(index=False).encode("utf-8"),
                "exceptions.csv",
                "text/csv"
            )

        else:
            st.info("No matching exception records.")

    st.divider()

    st.markdown("### Search Individual Exception")

    exception_id = st.number_input(
        "Exception ID",
        min_value=1,
        step=1,
        value=1
    )

    if st.button("Search Exception"):

        exception = get_api(
            f"/api/exceptions/{int(exception_id)}"
        )

        if exception and not show_error(exception):

            st.success("Exception details retrieved")
            st.json(exception)


# --------------------------------------------------
# PAGE 5: RECONCILIATION
# --------------------------------------------------

elif selected_page == "🔄 Reconciliation":

    st.title("🔄 Reconciliation Summary")

    if reconciliation and not show_error(reconciliation):

        rec = reconciliation.get("reconciliation_data", {})
        exc = reconciliation.get("exceptions", {})

        r1, r2, r3 = st.columns(3)

        r1.metric("Orders", rec.get("total_orders", 0))
        r2.metric("Payments", rec.get("total_payments", 0))
        r3.metric("Settlements", rec.get("total_settlements", 0))

        r4, r5, r6 = st.columns(3)

        r4.metric("Refunds", rec.get("total_refunds", 0))
        r5.metric("Chargebacks", rec.get("total_chargebacks", 0))
        r6.metric("COD Remittances", rec.get("total_cod_remittances", 0))

        st.divider()

        st.markdown("### Exception Position")

        st.metric("Exception Count", exc.get("count", 0))

        st.metric(
            "Exception Amount",
            f'₹{exc.get("amount_rupees", 0):,.2f}'
        )

        st.info(reconciliation.get("note", ""))

    else:
        st.warning("Reconciliation information could not be loaded.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PayRecon | Payment Reconciliation System | "
    "FastAPI + Streamlit + SQLAlchemy + SQLite"
)
