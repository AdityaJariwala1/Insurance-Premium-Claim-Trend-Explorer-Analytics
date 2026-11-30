
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Insurance Premium & Claim Trend Explorer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }

    .main-title {
        font-size: 32px;
        font-weight: bold;
        color: #17365d;
    }

    .subtitle {
        color: #64748b;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e5e7eb;
        padding: 15px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# APPLICATION TITLE
# --------------------------------------------------

st.markdown(
    '<p class="main-title">Insurance Premium & Claim Trend Explorer</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Descriptive analytics dashboard for insurance portfolio data</p>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# REQUIRED DATASET COLUMNS
# --------------------------------------------------

REQUIRED_COLUMNS = [
    "policy_id",
    "policy_type",
    "start_date",
    "end_date",
    "premium",
    "claim_count",
    "claim_amount",
    "claim_status"
]


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data
def load_data(file):
    return pd.read_csv(file)


def find_default_dataset():

    possible_paths = [
        Path("data/insurance_data.csv"),
        Path("insurance_data.csv")
    ]

    for path in possible_paths:
        if path.exists():
            return path

    return None


uploaded_file = st.sidebar.file_uploader(
    "Upload Insurance Dataset (CSV)",
    type=["csv"]
)

try:

    if uploaded_file is not None:
        df = load_data(uploaded_file)

    else:
        default_path = find_default_dataset()

        if default_path is None:
            st.info(
                "Please upload your insurance_data.csv file "
                "using the sidebar to start the dashboard."
            )
            st.stop()

        df = load_data(default_path)

except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()


# --------------------------------------------------
# COLUMN NAME STANDARDIZATION
# --------------------------------------------------

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)


# --------------------------------------------------
# CHECK REQUIRED COLUMNS
# --------------------------------------------------

missing_columns = [
    col for col in REQUIRED_COLUMNS
    if col not in df.columns
]

if missing_columns:

    st.error(
        "Your dataset is missing these required columns: "
        + ", ".join(missing_columns)
    )

    st.write("Available columns:", list(df.columns))

    st.info(
        "Please check your CSV column names and upload the corrected dataset."
    )

    st.stop()


# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

df = df.copy()

# Remove duplicate records
original_rows = len(df)

df = df.drop_duplicates()

duplicate_rows = original_rows - len(df)

# Clean text columns
df["policy_id"] = df["policy_id"].astype("string").str.strip()

df["policy_type"] = (
    df["policy_type"]
    .astype("string")
    .str.strip()
    .str.title()
)

df["claim_status"] = (
    df["claim_status"]
    .astype("string")
    .str.strip()
    .str.title()
)

# Convert date columns
df["start_date"] = pd.to_datetime(
    df["start_date"],
    errors="coerce"
)

df["end_date"] = pd.to_datetime(
    df["end_date"],
    errors="coerce"
)

# Convert numeric columns
numeric_columns = [
    "premium",
    "claim_count",
    "claim_amount"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# Count missing values before filling numeric fields
missing_numeric = df[numeric_columns].isna().sum().sum()

# Remove records with missing essential information
df = df.dropna(
    subset=[
        "policy_id",
        "policy_type",
        "start_date",
        "end_date",
        "premium",
        "claim_count",
        "claim_amount",
        "claim_status"
    ]
)

# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

df["valid_period"] = df["end_date"] >= df["start_date"]

df["valid_amounts"] = (
    (df["premium"] >= 0) &
    (df["claim_amount"] >= 0) &
    (df["claim_count"] >= 0)
)

df["valid_claim_count"] = (
    df["claim_count"] == np.floor(df["claim_count"])
)

df["valid_record"] = (
    df["valid_period"] &
    df["valid_amounts"] &
    df["valid_claim_count"]
)

invalid_records = int((~df["valid_record"]).sum())

# Keep only valid records for analytics
valid_df = df[df["valid_record"]].copy()

if valid_df.empty:
    st.error(
        "No valid records are available after data validation. "
        "Please check your dates and numeric values."
    )
    st.stop()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.divider()
st.sidebar.header("Dashboard Filters")

policy_options = sorted(
    valid_df["policy_type"].dropna().unique().tolist()
)

selected_policy = st.sidebar.multiselect(
    "Select Policy Type",
    options=policy_options,
    default=policy_options
)

status_options = sorted(
    valid_df["claim_status"].dropna().unique().tolist()
)

selected_status = st.sidebar.multiselect(
    "Select Claim Status",
    options=status_options,
    default=status_options
)

filtered_df = valid_df[
    valid_df["policy_type"].isin(selected_policy) &
    valid_df["claim_status"].isin(selected_status)
].copy()

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()


# --------------------------------------------------
# CALCULATE KEY PERFORMANCE INDICATORS
# --------------------------------------------------

total_policies = filtered_df["policy_id"].nunique()

total_premium = filtered_df["premium"].sum()

total_claims = filtered_df["claim_count"].sum()

total_claim_amount = filtered_df["claim_amount"].sum()

claim_frequency = (
    total_claims / total_policies
    if total_policies > 0 else 0
)

claim_premium_ratio = (
    (total_claim_amount / total_premium) * 100
    if total_premium > 0 else 0
)


# --------------------------------------------------
# DASHBOARD METRICS
# --------------------------------------------------

st.subheader("Portfolio Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Policies",
    f"{total_policies:,}"
)

col2.metric(
    "Total Premium",
    f"₹{total_premium:,.2f}"
)

col3.metric(
    "Total Claim Amount",
    f"₹{total_claim_amount:,.2f}"
)

col4.metric(
    "Total Claims",
    f"{total_claims:,.0f}"
)

col5, col6 = st.columns(2)

col5.metric(
    "Claim Frequency",
    f"{claim_frequency:.2f}"
)

col6.metric(
    "Claim-to-Premium Ratio",
    f"{claim_premium_ratio:.2f}%"
)

st.caption(
    "Claim frequency = recorded claim count / distinct policies. "
    "Claim-to-premium ratio = total claim amount / total premium × 100."
)

st.divider()


# --------------------------------------------------
# POLICY TYPE ANALYSIS
# --------------------------------------------------

st.subheader("Policy Type Analysis")

portfolio_summary = (
    filtered_df.groupby("policy_type")
    .agg(
        total_policies=("policy_id", "nunique"),
        total_premium=("premium", "sum"),
        total_claims=("claim_count", "sum"),
        total_claim_amount=("claim_amount", "sum")
    )
    .reset_index()
)

portfolio_summary["claim_frequency"] = (
    portfolio_summary["total_claims"] /
    portfolio_summary["total_policies"].replace(0, np.nan)
)

portfolio_summary["claim_premium_ratio"] = (
    portfolio_summary["total_claim_amount"] /
    portfolio_summary["total_premium"].replace(0, np.nan)
) * 100

chart1, chart2 = st.columns(2)

with chart1:

    fig = px.bar(
        portfolio_summary,
        x="policy_type",
        y="total_premium",
        color="policy_type",
        title="Total Premium by Policy Type",
        labels={
            "policy_type": "Policy Type",
            "total_premium": "Premium Amount (₹)"
        },
        text_auto=".2s"
    )

    st.plotly_chart(fig, use_container_width=True)

with chart2:

    fig = px.bar(
        portfolio_summary,
        x="policy_type",
        y="total_claim_amount",
        color="policy_type",
        title="Total Claim Amount by Policy Type",
        labels={
            "policy_type": "Policy Type",
            "total_claim_amount": "Claim Amount (₹)"
        },
        text_auto=".2s"
    )

    st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# CLAIM STATUS ANALYSIS
# --------------------------------------------------

st.divider()

st.subheader("Claim Status Analysis")

status_summary = (
    filtered_df.groupby("claim_status")
    .size()
    .reset_index(name="record_count")
)

fig = px.pie(
    status_summary,
    names="claim_status",
    values="record_count",
    title="Distribution of Claim Status",
    hole=0.4
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# CLAIM FREQUENCY ANALYSIS
# --------------------------------------------------

st.divider()

st.subheader("Claim Frequency Analysis")

fig = px.bar(
    portfolio_summary,
    x="policy_type",
    y="claim_frequency",
    color="policy_type",
    title="Claim Frequency by Policy Type",
    labels={
        "policy_type": "Policy Type",
        "claim_frequency": "Claims per Policy"
    },
    text_auto=".2f"
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# TIME PERIOD ANALYSIS
# --------------------------------------------------

st.divider()

st.subheader("Time Period Analysis")

time_df = filtered_df.copy()

time_df["month"] = (
    time_df["start_date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_summary = (
    time_df.groupby("month")
    .agg(
        total_premium=("premium", "sum"),
        total_claim_amount=("claim_amount", "sum"),
        total_claims=("claim_count", "sum"),
        total_policies=("policy_id", "nunique")
    )
    .reset_index()
)

monthly_summary["claim_frequency"] = (
    monthly_summary["total_claims"] /
    monthly_summary["total_policies"].replace(0, np.nan)
)

time_col1, time_col2 = st.columns(2)

with time_col1:

    fig = px.line(
        monthly_summary,
        x="month",
        y="total_premium",
        markers=True,
        title="Monthly Premium Trend",
        labels={
            "month": "Month",
            "total_premium": "Premium Amount (₹)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

with time_col2:

    fig = px.line(
        monthly_summary,
        x="month",
        y="total_claim_amount",
        markers=True,
        title="Monthly Claim Amount Trend",
        labels={
            "month": "Month",
            "total_claim_amount": "Claim Amount (₹)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# CLAIM-TO-PREMIUM RATIO ANALYSIS
# --------------------------------------------------

st.divider()

st.subheader("Claim-to-Premium Ratio by Policy Type")

fig = px.bar(
    portfolio_summary,
    x="policy_type",
    y="claim_premium_ratio",
    color="policy_type",
    title="Claim-to-Premium Ratio (%)",
    labels={
        "policy_type": "Policy Type",
        "claim_premium_ratio": "Ratio (%)"
    },
    text_auto=".2f"
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# DATA VALIDATION REPORT
# --------------------------------------------------

st.divider()

st.subheader("Data Cleaning & Validation Report")

report_col1, report_col2, report_col3 = st.columns(3)

report_col1.metric(
    "Original Records",
    f"{original_rows:,}"
)

report_col2.metric(
    "Duplicate Records Removed",
    f"{duplicate_rows:,}"
)

report_col3.metric(
    "Invalid Records",
    f"{invalid_records:,}"
)

st.write(
    "Missing numeric values detected before removing incomplete records:",
    int(missing_numeric)
)

validation_summary = pd.DataFrame({
    "Validation Check": [
        "Valid Policy Period",
        "Non-negative Premium and Claim Amount",
        "Non-negative Whole-number Claim Count"
    ],
    "Passed Records": [
        int(df["valid_period"].sum()),
        int(df["valid_amounts"].sum()),
        int(df["valid_claim_count"].sum())
    ],
    "Failed Records": [
        int((~df["valid_period"]).sum()),
        int((~df["valid_amounts"]).sum()),
        int((~df["valid_claim_count"]).sum())
    ]
})

st.dataframe(
    validation_summary,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# PORTFOLIO SUMMARY TABLE
# --------------------------------------------------

st.divider()

st.subheader("Portfolio Summary Table")

st.dataframe(
    portfolio_summary.round(2),
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# FILTERED DATA TABLE
# --------------------------------------------------

st.divider()

st.subheader("Filtered Insurance Dataset")

st.dataframe(
    filtered_df.drop(
        columns=[
            "valid_period",
            "valid_amounts",
            "valid_claim_count",
            "valid_record"
        ],
        errors="ignore"
    ),
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# DOWNLOAD REPORTS
# --------------------------------------------------

st.subheader("Download Reports")

download_col1, download_col2 = st.columns(2)

with download_col1:

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Dataset",
        data=csv_data,
        file_name="filtered_insurance_data.csv",
        mime="text/csv"
    )

with download_col2:

    summary_data = portfolio_summary.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Portfolio Summary",
        data=summary_data,
        file_name="portfolio_summary.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown("""
### About This Project

The Insurance Premium and Claim Trend Explorer is a descriptive
analytics application designed to explore synthetic insurance
portfolio data.

**Limitations:**
- The dataset may contain synthetic records.
- Trends are descriptive and do not establish causation.
- Policy start dates are used for time analysis; they are not
  actual claim occurrence dates.
- The dashboard does not determine individual coverage,
  claim approval, or eligibility.
""")

st.caption(
    "Insurance Premium & Claim Trend Explorer | "
    "Academic Project | 2026–27"
)
