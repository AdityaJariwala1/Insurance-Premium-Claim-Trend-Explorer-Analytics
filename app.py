
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Insurance Trend Explorer",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Insurance Premium and Claim Trend Explorer")

st.caption(
    "Descriptive analytics application using synthetic insurance records"
)

# ==========================================
# 2. LOAD DATASETS
# ==========================================

@st.cache_data
def load_data():

    valid = pd.read_csv("data/valid_insurance_data.csv")

    invalid = pd.read_csv("data/validation_report.csv")

    valid["start_date"] = pd.to_datetime(
        valid["start_date"], errors="coerce"
    )

    valid["end_date"] = pd.to_datetime(
        valid["end_date"], errors="coerce"
    )

    for col in ["premium", "claim_count", "claim_amount"]:
        valid[col] = pd.to_numeric(
            valid[col], errors="coerce"
        )

    return valid, invalid


df, invalid_df = load_data()

# ==========================================
# 3. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("Dashboard Filters")

policy_types = sorted(df["policy_type"].dropna().unique())

selected_policy = st.sidebar.multiselect(
    "Select Policy Type",
    policy_types,
    default=policy_types
)

min_date = df["start_date"].min().date()
max_date = df["start_date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Policy Start Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered = df[
        (df["policy_type"].isin(selected_policy)) &
        (df["start_date"].dt.date >= start_date) &
        (df["start_date"].dt.date <= end_date)
    ].copy()

else:
    filtered = df[
        df["policy_type"].isin(selected_policy)
    ].copy()


# ==========================================
# 4. DASHBOARD OVERVIEW
# ==========================================

st.header("Portfolio Overview")

total_policies = filtered["policy_id"].nunique()

total_premium = filtered["premium"].sum()

total_claims = filtered["claim_count"].sum()

total_claim_amount = filtered["claim_amount"].sum()

claim_frequency = (
    total_claims / total_policies
    if total_policies else 0
)

average_premium = (
    total_premium / total_policies
    if total_policies else 0
)

claim_ratio = (
    total_claim_amount / total_premium * 100
    if total_premium else None
)

# KPI Cards

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Policies",
    f"{total_policies:,}"
)

c2.metric(
    "Total Premium",
    f"₹{total_premium:,.0f}"
)

c3.metric(
    "Total Claims",
    f"{total_claims:,.0f}"
)

c4.metric(
    "Claim Frequency",
    f"{claim_frequency:.2f}"
)

c5, c6, c7 = st.columns(3)

c5.metric(
    "Total Claim Amount",
    f"₹{total_claim_amount:,.0f}"
)

c6.metric(
    "Average Premium",
    f"₹{average_premium:,.0f}"
)

c7.metric(
    "Claim-to-Premium Ratio",
    f"{claim_ratio:.2f}%" if claim_ratio is not None else "N/A"
)

st.divider()


# ==========================================
# 5. PORTFOLIO SEGMENT ANALYSIS
# ==========================================

st.header("Portfolio Segment Analysis")

if not filtered.empty:

    summary = filtered.groupby("policy_type").agg(

        policies=("policy_id", "nunique"),

        premium=("premium", "sum"),

        claims=("claim_count", "sum"),

        claim_amount=("claim_amount", "sum")

    ).reset_index()

    summary["claim_frequency"] = (
        summary["claims"] / summary["policies"]
    )

    st.dataframe(
        summary,
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            summary,
            x="policy_type",
            y="premium",
            color="policy_type",
            title="Premium by Policy Type",
            labels={
                "premium": "Premium (₹)",
                "policy_type": "Policy Type"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.bar(
            summary,
            x="policy_type",
            y="claim_amount",
            color="policy_type",
            title="Claim Amount by Policy Type",
            labels={
                "claim_amount": "Claim Amount (₹)",
                "policy_type": "Policy Type"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    fig = px.bar(
        summary,
        x="policy_type",
        y="claim_frequency",
        color="policy_type",
        title="Claim Frequency by Policy Type"
    )

    st.plotly_chart(fig, use_container_width=True)

else:

    st.warning("No valid records match the selected filters.")


st.divider()


# ==========================================
# 6. CLAIM STATUS ANALYSIS
# ==========================================

st.header("Claim Status Analysis")

if not filtered.empty:

    status_data = (
        filtered["claim_status"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    status_data.columns = [
        "claim_status",
        "record_count"
    ]

    fig = px.pie(
        status_data,
        names="claim_status",
        values="record_count",
        hole=0.4,
        title="Claim Status Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)


st.divider()


# ==========================================
# 7. TIME PERIOD ANALYSIS
# ==========================================

st.header("Time Period Analysis")

if not filtered.empty:

    time_data = filtered.copy()

    time_data["month"] = (
        time_data["start_date"]
        .dt.to_period("M")
        .astype(str)
    )

    time_data["quarter"] = (
        time_data["start_date"]
        .dt.to_period("Q")
        .astype(str)
    )

    time_data["year"] = (
        time_data["start_date"]
        .dt.year
    )

    monthly = time_data.groupby("month").agg(
        premium=("premium", "sum"),
        claims=("claim_count", "sum"),
        claim_amount=("claim_amount", "sum")
    ).reset_index()

    quarterly = time_data.groupby("quarter").agg(
        premium=("premium", "sum"),
        claims=("claim_count", "sum"),
        claim_amount=("claim_amount", "sum")
    ).reset_index()

    yearly = time_data.groupby("year").agg(
        premium=("premium", "sum"),
        claims=("claim_count", "sum"),
        claim_amount=("claim_amount", "sum")
    ).reset_index()

    tab1, tab2, tab3 = st.tabs([
        "Monthly",
        "Quarterly",
        "Yearly"
    ])

    with tab1:

        metric = st.selectbox(
            "Monthly Metric",
            ["premium", "claims", "claim_amount"],
            key="monthly_metric"
        )

        fig = px.line(
            monthly,
            x="month",
            y=metric,
            markers=True,
            title=f"Monthly {metric.replace('_', ' ').title()} Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(monthly, use_container_width=True)

    with tab2:

        fig = px.bar(
            quarterly,
            x="quarter",
            y="premium",
            title="Quarterly Premium Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(quarterly, use_container_width=True)

    with tab3:

        fig = px.bar(
            yearly,
            x="year",
            y="premium",
            title="Yearly Premium Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(yearly, use_container_width=True)


st.divider()


# ==========================================
# 8. DATA VALIDATION REPORT
# ==========================================

st.header("Data Quality and Validation")

v1, v2, v3 = st.columns(3)

total_records = len(df) + len(invalid_df)

v1.metric(
    "Valid Records",
    len(df)
)

v2.metric(
    "Invalid Records",
    len(invalid_df)
)

quality_score = (
    len(df) / total_records * 100
    if total_records else 0
)

v3.metric(
    "Valid Record Percentage",
    f"{quality_score:.2f}%"
)

st.subheader("Invalid Records")

if not invalid_df.empty:

    st.dataframe(
        invalid_df,
        use_container_width=True
    )

else:

    st.success("No invalid records found.")


st.divider()


# ==========================================
# 9. DOWNLOAD REPORTS
# ==========================================

st.header("Download Reports")

d1, d2 = st.columns(2)

with d1:

    st.download_button(
        "Download Filtered Dataset",
        filtered.to_csv(index=False),
        "filtered_insurance_data.csv",
        "text/csv"
    )

with d2:

    st.download_button(
        "Download Validation Report",
        invalid_df.to_csv(index=False),
        "validation_report.csv",
        "text/csv"
    )


# ==========================================
# 10. DISCLAIMER
# ==========================================

st.divider()

st.info(
    """
    IMPORTANT DISCLAIMER:

    This application provides descriptive analytics only.

    Observed trends and relationships do not establish causation.

    This application does not determine individual insurance
    coverage, claim approval or eligibility.
    """
)

st.caption(
    "Insurance Premium and Claim Trend Explorer | "
    "Python • Pandas • Streamlit • Plotly"
)
