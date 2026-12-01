
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Insurance Premium & Claim Trend Explorer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. CUSTOM CSS
# ==================================================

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


# ==================================================
# 3. APPLICATION HEADER
# ==================================================

st.markdown(
    '<p class="main-title">Insurance Premium & Claim Trend Explorer</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Descriptive analytics for insurance portfolio data</p>',
    unsafe_allow_html=True
)

st.divider()


# ==================================================
# 4. REQUIRED DATASET COLUMNS
# ==================================================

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


# ==================================================
# 5. LOAD DATASET
# ==================================================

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
    "Upload Insurance Dataset",
    type=["csv"]
)

try:

    if uploaded_file is not None:

        df = load_data(uploaded_file)

    else:

        default_path = find_default_dataset()

        if default_path is None:

            st.info(
                "Please upload your insurance_data.csv "
                "file using the sidebar."
            )

            st.stop()

        df = load_data(default_path)

except Exception as error:

    st.error(f"Dataset loading error: {error}")
    st.stop()


# ==================================================
# 6. STANDARDIZE COLUMN NAMES
# ==================================================

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

missing_columns = [
    col for col in REQUIRED_COLUMNS
    if col not in df.columns
]

if missing_columns:

    st.error(
        "Missing required columns: "
        + ", ".join(missing_columns)
    )

    st.write("Available columns:", list(df.columns))

    st.stop()


# ==================================================
# 7. DATA CLEANING
# ==================================================

df = df.copy()

original_rows = len(df)

# Remove duplicate rows
df = df.drop_duplicates()

duplicate_rows = original_rows - len(df)

# Standardize text columns
df["policy_id"] = (
    df["policy_id"]
    .astype("string")
    .str.strip()
)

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

# Count missing numeric values
missing_numeric = int(
    df[numeric_columns].isna().sum().sum()
)

# Remove records with missing essential values
before_missing_removal = len(df)

df = df.dropna(
    subset=REQUIRED_COLUMNS
)

missing_records_removed = (
    before_missing_removal - len(df)
)

if df.empty:

    st.error(
        "No records remain after removing incomplete data."
    )

    st.stop()


# ==================================================
# 8. DATA VALIDATION
# ==================================================

df["valid_period"] = (
    df["end_date"] >= df["start_date"]
)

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

invalid_records = int(
    (~df["valid_record"]).sum()
)

# Keep valid records for analysis
valid_df = df[
    df["valid_record"]
].copy()

if valid_df.empty:

    st.error(
        "No valid records found. "
        "Please check your dates and numerical values."
    )

    st.stop()


# ==================================================
# 9. SIDEBAR FILTERS
# ==================================================

st.sidebar.divider()
st.sidebar.header("Dashboard Filters")

policy_options = sorted(
    valid_df["policy_type"].dropna().unique().tolist()
)

status_options = sorted(
    valid_df["claim_status"].dropna().unique().tolist()
)

selected_policy = st.sidebar.multiselect(
    "Select Policy Type",
    options=policy_options,
    default=policy_options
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

    st.warning(
        "No records match your selected filters."
    )

    st.stop()


# ==================================================
# 10. CALCULATE MAIN METRICS
# ==================================================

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


# ==================================================
# 11. DASHBOARD OVERVIEW
# ==================================================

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
    "Claim-to-premium ratio = claim amount / premium × 100."
)

st.divider()


# ==================================================
# 12. POLICY TYPE ANALYSIS
# ==================================================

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
            "total_premium": "Premium (₹)"
        },
        text_auto=".2s"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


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

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# 13. CLAIM STATUS ANALYSIS
# ==================================================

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

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==================================================
# 14. CLAIM FREQUENCY ANALYSIS
# ==================================================

st.divider()

st.subheader("Claim Frequency by Policy Type")

fig = px.bar(
    portfolio_summary,
    x="policy_type",
    y="claim_frequency",
    color="policy_type",
    title="Claim Frequency Analysis",
    labels={
        "policy_type": "Policy Type",
        "claim_frequency": "Claims per Policy"
    },
    text_auto=".2f"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==================================================
# 15. MONTHLY, QUARTERLY AND YEARLY ANALYSIS
# ==================================================

st.divider()

st.subheader("Monthly, Quarterly and Yearly Comparison")

st.write(
    "Compare insurance premiums, claim amounts and claim "
    "frequency across different time periods."
)

time_df = filtered_df.copy()

# Create monthly period
time_df["month"] = (
    time_df["start_date"]
    .dt.to_period("M")
    .astype(str)
)

# Create quarterly period
time_df["quarter"] = (
    time_df["start_date"]
    .dt.to_period("Q")
    .astype(str)
)

# Create yearly period
time_df["year"] = (
    time_df["start_date"]
    .dt.year
    .astype(str)
)


# ==================================================
# 16. PERIOD SUMMARY FUNCTION
# ==================================================

def create_period_summary(data, period_column):

    summary = (
        data.groupby(period_column)
        .agg(
            total_premium=("premium", "sum"),
            total_claim_amount=("claim_amount", "sum"),
            total_claims=("claim_count", "sum"),
            total_policies=("policy_id", "nunique")
        )
        .reset_index()
    )

    summary["claim_frequency"] = (
        summary["total_claims"] /
        summary["total_policies"].replace(0, np.nan)
    )

    summary["claim_premium_ratio"] = (
        summary["total_claim_amount"] /
        summary["total_premium"].replace(0, np.nan)
    ) * 100

    return summary


# Generate all summaries

monthly_summary = create_period_summary(
    time_df,
    "month"
)

quarterly_summary = create_period_summary(
    time_df,
    "quarter"
)

yearly_summary = create_period_summary(
    time_df,
    "year"
)


# ==================================================
# 17. SELECT COMPARISON PERIOD
# ==================================================

analysis_type = st.radio(
    "Choose Comparison Period",
    ["Monthly", "Quarterly", "Yearly"],
    horizontal=True
)

if analysis_type == "Monthly":

    selected_summary = monthly_summary
    period_column = "month"

elif analysis_type == "Quarterly":

    selected_summary = quarterly_summary
    period_column = "quarter"

else:

    selected_summary = yearly_summary
    period_column = "year"


# ==================================================
# 18. PREMIUM COMPARISON
# ==================================================

st.subheader(
    f"{analysis_type} Premium Comparison"
)

fig = px.bar(
    selected_summary,
    x=period_column,
    y="total_premium",
    color=period_column,
    title=f"{analysis_type} Premium Trend",
    labels={
        period_column: analysis_type,
        "total_premium": "Premium Amount (₹)"
    },
    text_auto=".2s"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==================================================
# 19. CLAIM AMOUNT COMPARISON
# ==================================================

st.subheader(
    f"{analysis_type} Claim Amount Comparison"
)

fig = px.bar(
    selected_summary,
    x=period_column,
    y="total_claim_amount",
    color=period_column,
    title=f"{analysis_type} Claim Amount Trend",
    labels={
        period_column: analysis_type,
        "total_claim_amount": "Claim Amount (₹)"
    },
    text_auto=".2s"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==================================================
# 20. CLAIM FREQUENCY COMPARISON
# ==================================================

st.subheader(
    f"{analysis_type} Claim Frequency"
)

fig = px.line(
    selected_summary,
    x=period_column,
    y="claim_frequency",
    markers=True,
    title=f"{analysis_type} Claim Frequency Trend",
    labels={
        period_column: analysis_type,
        "claim_frequency": "Claims per Policy"
    }
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==================================================
# 21. CLAIM-TO-PREMIUM RATIO COMPARISON
# ==================================================

st.subheader(
    f"{analysis_type} Claim-to-Premium Ratio"
)

fig = px.bar(
    selected_summary,
    x=period_column,
    y="claim_premium_ratio",
    color=period_column,
    title=f"{analysis_type} Claim-to-Premium Ratio",
    labels={
        period_column: analysis_type,
        "claim_premium_ratio": "Ratio (%)"
    },
    text_auto=".2f"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==================================================
# 22. PERIOD SUMMARY TABLE
# ==================================================

st.subheader(
    f"{analysis_type} Summary Table"
)

st.dataframe(
    selected_summary.round(2),
    use_container_width=True,
    hide_index=True
)


# ==================================================
# 23. DATA CLEANING AND VALIDATION REPORT
# ==================================================

st.divider()

st.subheader("Data Cleaning and Validation Report")

report_col1, report_col2, report_col3, report_col4 = (
    st.columns(4)
)

report_col1.metric(
    "Original Records",
    f"{original_rows:,}"
)

report_col2.metric(
    "Duplicates Removed",
    f"{duplicate_rows:,}"
)

report_col3.metric(
    "Missing Records Removed",
    f"{missing_records_removed:,}"
)

report_col4.metric(
    "Invalid Records",
    f"{invalid_records:,}"
)

st.write(
    "Missing numeric values detected before incomplete "
    "records were removed:",
    missing_numeric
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


# ==================================================
# 24. PORTFOLIO SUMMARY TABLE
# ==================================================

st.divider()

st.subheader("Portfolio Summary")

st.dataframe(
    portfolio_summary.round(2),
    use_container_width=True,
    hide_index=True
)


# ==================================================
# 25. FILTERED DATASET
# ==================================================

st.divider()

st.subheader("Filtered Insurance Dataset")

display_df = filtered_df.drop(
    columns=[
        "valid_period",
        "valid_amounts",
        "valid_claim_count",
        "valid_record"
    ],
    errors="ignore"
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# ==================================================
# 26. DOWNLOAD REPORTS
# ==================================================

st.divider()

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


# ==================================================
# 27. FOOTER
# ==================================================

st.divider()

st.markdown("""
### About This Project

Insurance Premium and Claim Trend Explorer is a
descriptive analytics application designed to analyze
insurance portfolio data.

**Project Limitations:**

- The application may use synthetic insurance records.
- Results depend on the quality of the uploaded dataset.
- Monthly, quarterly and yearly comparisons use policy start dates.
- These comparisons do not represent actual claim occurrence dates.
- Descriptive trends do not establish causation.
- The application does not determine individual policy
  coverage, claim approval or eligibility.
""")

st.caption(
    "Insurance Premium & Claim Trend Explorer | "
    "Academic Project | 2026–27"
)
