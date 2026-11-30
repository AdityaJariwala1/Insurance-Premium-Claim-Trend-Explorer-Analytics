
import pandas as pd

# 1. Load cleaned dataset
df = pd.read_csv("data/cleaned_insurance_data.csv")

print("Starting Data Validation...")
print("Total Records:", len(df))

# 2. Create validation error column
df["validation_error"] = ""

# 3. Function to record errors
def add_error(condition, message):
    df.loc[condition, "validation_error"] += message + "; "

# 4. Validate Policy ID
add_error(
    df["policy_id"].isna() |
    (df["policy_id"].astype("string").str.strip() == ""),
    "Missing Policy ID"
)

add_error(
    df["policy_id"].notna() &
    df["policy_id"].duplicated(keep=False),
    "Duplicate Policy ID"
)

# 5. Validate Policy Type
add_error(
    df["policy_type"].isna(),
    "Missing Policy Type"
)

# 6. Validate Start and End Dates
df["start_date"] = pd.to_datetime(
    df["start_date"], errors="coerce"
)

df["end_date"] = pd.to_datetime(
    df["end_date"], errors="coerce"
)

add_error(
    df["start_date"].isna(),
    "Invalid Start Date"
)

add_error(
    df["end_date"].isna(),
    "Invalid End Date"
)

add_error(
    df["start_date"].notna() &
    df["end_date"].notna() &
    (df["end_date"] < df["start_date"]),
    "Invalid Policy Period"
)

# 7. Validate Premium
add_error(
    df["premium"].isna() |
    (df["premium"] < 0),
    "Invalid Premium Amount"
)

# 8. Validate Claim Count
add_error(
    df["claim_count"].isna() |
    (df["claim_count"] < 0) |
    (df["claim_count"] % 1 != 0),
    "Invalid Claim Count"
)

# 9. Validate Claim Amount
add_error(
    df["claim_amount"].isna() |
    (df["claim_amount"] < 0),
    "Invalid Claim Amount"
)

# 10. Validate Claim Status
allowed_status = [
    "Approved",
    "Pending",
    "Rejected",
    "None"
]

add_error(
    ~df["claim_status"].isin(allowed_status),
    "Invalid Claim Status"
)

# 11. Separate valid and invalid records
valid_df = df[
    df["validation_error"] == ""
].copy()

invalid_df = df[
    df["validation_error"] != ""
].copy()

# 12. Save validation results
valid_df.to_csv(
    "data/valid_insurance_data.csv",
    index=False
)

invalid_df.to_csv(
    "data/validation_report.csv",
    index=False
)

# 13. Display validation summary
print("\n========== VALIDATION SUMMARY ==========")

print("Total Records:", len(df))
print("Valid Records:", len(valid_df))
print("Invalid Records:", len(invalid_df))

print("\nValidation Errors:")
print(invalid_df[["policy_id", "validation_error"]])

print("\nValidation Completed Successfully!")
