
import pandas as pd

# -----------------------------------
# 1. Load valid insurance dataset
# -----------------------------------

df = pd.read_csv("data/valid_insurance_data.csv")

print("Insurance Analytics Started!")
print("Total Valid Policies:", len(df))


# -----------------------------------
# 2. Calculate overall metrics
# -----------------------------------

total_policies = df["policy_id"].nunique()

total_premium = df["premium"].sum()

total_claims = df["claim_count"].sum()

total_claim_amount = df["claim_amount"].sum()

average_premium = (
    total_premium / total_policies
    if total_policies > 0 else 0
)

claim_frequency = (
    total_claims / total_policies
    if total_policies > 0 else 0
)

average_claim_amount = (
    total_claim_amount / total_claims
    if total_claims > 0 else 0
)

claim_to_premium_ratio = (
    (total_claim_amount / total_premium) * 100
    if total_premium > 0 else 0
)


# -----------------------------------
# 3. Display overall results
# -----------------------------------

print("\n========== OVERALL PORTFOLIO ANALYSIS ==========")

print("Total Policies:", total_policies)

print("Total Premium: ₹", round(total_premium, 2))

print("Total Claims:", total_claims)

print("Total Claim Amount: ₹", round(total_claim_amount, 2))

print("Average Premium: ₹", round(average_premium, 2))

print("Claim Frequency:", round(claim_frequency, 2))

print("Average Claim Amount: ₹", round(average_claim_amount, 2))

print(
    "Claim-to-Premium Ratio:",
    round(claim_to_premium_ratio, 2), "%"
)


# -----------------------------------
# 4. Policy type wise analysis
# -----------------------------------

summary = df.groupby("policy_type").agg(

    total_policies=("policy_id", "nunique"),

    total_premium=("premium", "sum"),

    total_claims=("claim_count", "sum"),

    total_claim_amount=("claim_amount", "sum")

).reset_index()


# -----------------------------------
# 5. Calculate segment metrics
# -----------------------------------

summary["average_premium"] = (
    summary["total_premium"] /
    summary["total_policies"]
)

summary["claim_frequency"] = (
    summary["total_claims"] /
    summary["total_policies"]
)

summary["claim_to_premium_ratio"] = (
    summary["total_claim_amount"] /
    summary["total_premium"] * 100
).where(summary["total_premium"] > 0, 0)


# -----------------------------------
# 6. Display segment analysis
# -----------------------------------

print("\n========== POLICY TYPE ANALYSIS ==========")

print(summary.to_string(index=False))


# -----------------------------------
# 7. Find highest premium segment
# -----------------------------------

highest_premium = summary.loc[
    summary["total_premium"].idxmax()
]

print("\nHighest Premium Segment:")

print(highest_premium["policy_type"])


# -----------------------------------
# 8. Find highest claim amount segment
# -----------------------------------

highest_claim = summary.loc[
    summary["total_claim_amount"].idxmax()
]

print("\nHighest Claim Amount Segment:")

print(highest_claim["policy_type"])


# -----------------------------------
# 9. Save portfolio summary
# -----------------------------------

summary.to_csv(
    "data/portfolio_summary.csv",
    index=False
)

print("\nPortfolio Summary Saved Successfully!")

print("Analytics Completed Successfully!")
