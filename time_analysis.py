
import pandas as pd
import plotly.express as px
import os

# -----------------------------------
# 1. Load valid insurance dataset
# -----------------------------------

df = pd.read_csv("data/valid_insurance_data.csv")

df["start_date"] = pd.to_datetime(df["start_date"])

print("Time Period Analysis Started!")

# Create visualization folder
os.makedirs("visualizations", exist_ok=True)


# -----------------------------------
# 2. Monthly Analysis
# -----------------------------------

df["month"] = df["start_date"].dt.to_period("M").astype(str)

monthly = df.groupby("month").agg(
    total_policies=("policy_id", "nunique"),
    total_premium=("premium", "sum"),
    total_claims=("claim_count", "sum"),
    total_claim_amount=("claim_amount", "sum")
).reset_index()

monthly.to_csv(
    "data/monthly_analysis.csv",
    index=False
)

# Monthly Premium Chart
fig1 = px.line(
    monthly,
    x="month",
    y="total_premium",
    markers=True,
    title="Monthly Premium Trend",
    labels={
        "month": "Month",
        "total_premium": "Premium Amount (₹)"
    }
)

fig1.write_html(
    "visualizations/monthly_premium.html"
)


# -----------------------------------
# 3. Quarterly Analysis
# -----------------------------------

df["quarter"] = (
    df["start_date"].dt.to_period("Q").astype(str)
)

quarterly = df.groupby("quarter").agg(
    total_policies=("policy_id", "nunique"),
    total_premium=("premium", "sum"),
    total_claims=("claim_count", "sum"),
    total_claim_amount=("claim_amount", "sum")
).reset_index()

quarterly.to_csv(
    "data/quarterly_analysis.csv",
    index=False
)

fig2 = px.bar(
    quarterly,
    x="quarter",
    y="total_premium",
    title="Quarterly Premium Comparison",
    labels={
        "quarter": "Quarter",
        "total_premium": "Premium Amount (₹)"
    }
)

fig2.write_html(
    "visualizations/quarterly_premium.html"
)


# -----------------------------------
# 4. Yearly Analysis
# -----------------------------------

df["year"] = df["start_date"].dt.year

yearly = df.groupby("year").agg(
    total_policies=("policy_id", "nunique"),
    total_premium=("premium", "sum"),
    total_claims=("claim_count", "sum"),
    total_claim_amount=("claim_amount", "sum")
).reset_index()

yearly.to_csv(
    "data/yearly_analysis.csv",
    index=False
)

fig3 = px.bar(
    yearly,
    x="year",
    y="total_premium",
    title="Yearly Premium Comparison",
    labels={
        "year": "Year",
        "total_premium": "Premium Amount (₹)"
    }
)

fig3.write_html(
    "visualizations/yearly_premium.html"
)


# -----------------------------------
# 5. Monthly Claim Amount Analysis
# -----------------------------------

fig4 = px.line(
    monthly,
    x="month",
    y="total_claim_amount",
    markers=True,
    title="Monthly Claim Amount Trend",
    labels={
        "month": "Policy Start Month",
        "total_claim_amount": "Claim Amount (₹)"
    }
)

fig4.write_html(
    "visualizations/monthly_claim_amount.html"
)


# -----------------------------------
# 6. Compare Two Years
# -----------------------------------

print("\n========== YEARLY COMPARISON ==========")

if len(yearly) >= 2:

    previous = yearly.iloc[-2]
    current = yearly.iloc[-1]

    previous_premium = previous["total_premium"]
    current_premium = current["total_premium"]

    print("Previous Year:", previous["year"])
    print("Current Year:", current["year"])

    print("Previous Premium:", previous_premium)
    print("Current Premium:", current_premium)

    if previous_premium != 0:

        percentage_change = (
            (current_premium - previous_premium)
            / previous_premium
        ) * 100

        print(
            "Premium Percentage Change:",
            round(percentage_change, 2), "%"
        )

    else:
        print("Premium Percentage Change: N/A")

else:
    print("Not enough years for comparison.")


# -----------------------------------
# 7. Display results
# -----------------------------------

print("\n========== MONTHLY ANALYSIS ==========")
print(monthly.to_string(index=False))

print("\n========== QUARTERLY ANALYSIS ==========")
print(quarterly.to_string(index=False))

print("\n========== YEARLY ANALYSIS ==========")
print(yearly.to_string(index=False))


# -----------------------------------
# 8. Completion
# -----------------------------------

print("\nTime Period Analysis Completed!")

print("Monthly, Quarterly and Yearly reports saved.")

print(
    "\nNote: Descriptive trends do not establish causation."
)
