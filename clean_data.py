
import pandas as pd

# 1. Load original dataset
df = pd.read_csv("data/insurance_data.csv")

print("Original Dataset Loaded Successfully!")
print("Total Records:", len(df))

# 2. Remove unnecessary spaces
df["policy_type"] = (
    df["policy_type"]
    .astype("string")
    .str.strip()
)

df["claim_status"] = (
    df["claim_status"]
    .astype("string")
    .str.strip()
)

# 3. Standardize policy categories
df["policy_type"] = df["policy_type"].str.title()

# 4. Standardize claim status
df["claim_status"] = df["claim_status"].str.title()

# 5. Convert dates into datetime format
df["start_date"] = pd.to_datetime(
    df["start_date"],
    errors="coerce"
)

df["end_date"] = pd.to_datetime(
    df["end_date"],
    errors="coerce"
)

# 6. Convert numerical columns
numeric_columns = [
    "premium",
    "claim_count",
    "claim_amount"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# 7. Handle empty text values
df["policy_type"] = df["policy_type"].replace(
    "", pd.NA
)

df["claim_status"] = df["claim_status"].replace(
    "", pd.NA
)

# 8. Display missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 9. Display cleaned categories
print("\nPolicy Categories:")
print(df["policy_type"].unique())

# 10. Save cleaned dataset
df.to_csv(
    "data/cleaned_insurance_data.csv",
    index=False
)

print("\nData Cleaning Completed Successfully!")

print("Cleaned Dataset Saved!")
