
import pandas as pd
import plotly.express as px
import os

# -----------------------------------
# 1. Load datasets
# -----------------------------------

summary = pd.read_csv("data/portfolio_summary.csv")

df = pd.read_csv("data/valid_insurance_data.csv")

print("Creating Insurance Visualizations...")

# Create output folder
os.makedirs("visualizations", exist_ok=True)


# -----------------------------------
# 2. Premium by Policy Type
# -----------------------------------

fig1 = px.bar(
    summary,
    x="policy_type",
    y="total_premium",
    color="policy_type",
    title="Total Premium by Policy Type",
    labels={
        "policy_type": "Policy Type",
        "total_premium": "Total Premium (₹)"
    },
    text_auto=".2s"
)

fig1.update_layout(
    template="plotly_white"
)

fig1.write_html(
    "visualizations/premium_by_policy.html"
)


# -----------------------------------
# 3. Claim Amount by Policy Type
# -----------------------------------

fig2 = px.bar(
    summary,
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

fig2.update_layout(
    template="plotly_white"
)

fig2.write_html(
    "visualizations/claim_amount_by_policy.html"
)


# -----------------------------------
# 4. Claim Status Distribution
# -----------------------------------

status_counts = (
    df["claim_status"]
    .value_counts()
    .reset_index()
)

status_counts.columns = [
    "claim_status",
    "record_count"
]

fig3 = px.pie(
    status_counts,
    names="claim_status",
    values="record_count",
    title="Claim Status Distribution",
    hole=0.4
)

fig3.write_html(
    "visualizations/claim_status_distribution.html"
)


# -----------------------------------
# 5. Claim Frequency Comparison
# -----------------------------------

fig4 = px.bar(
    summary,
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

fig4.write_html(
    "visualizations/claim_frequency.html"
)


# -----------------------------------
# 6. Premium vs Claim Amount
# -----------------------------------

fig5 = px.scatter(
    df,
    x="premium",
    y="claim_amount",
    color="policy_type",
    size="claim_count",
    hover_data=["policy_id", "claim_status"],
    title="Premium vs Claim Amount",
    labels={
        "premium": "Premium (₹)",
        "claim_amount": "Claim Amount (₹)"
    }
)

fig5.write_html(
    "visualizations/premium_vs_claim.html"
)


# -----------------------------------
# 7. Display completion message
# -----------------------------------

print("\nAll Visualizations Created Successfully!")

print("Check the visualizations folder.")

print("\nGenerated Charts:")

print("1. Premium by Policy Type")
print("2. Claim Amount by Policy Type")
print("3. Claim Status Distribution")
print("4. Claim Frequency")
print("5. Premium vs Claim Amount")
