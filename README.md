# Insurance Premium and Claim Trend Explorer 📊

### A Descriptive Analytics Application Using Python

## 📌 Project Overview

The **Insurance Premium and Claim Trend Explorer** is a Python-based descriptive analytics application designed to analyse synthetic insurance policy and claim records.

Insurance datasets can contain inconsistent policy categories, invalid coverage dates, missing values and incorrect monetary amounts. These issues can make portfolio summaries unreliable.

This project provides a structured data analytics workflow to clean, validate, analyse and visualise insurance records through an interactive dashboard.

The application helps users understand premium distribution, claim frequency, claim amounts and portfolio trends across different insurance categories and time periods.

> **Disclaimer:** This application uses synthetic data for educational and demonstration purposes. Descriptive trends do not establish causation. The application does not determine individual insurance coverage, claim approval or eligibility.

---

## 🎯 Project Objectives

- Clean and standardise inconsistent insurance categories.
- Validate policy coverage periods and dates.
- Validate premium amounts, claim counts and claim amounts.
- Identify missing and invalid records.
- Calculate claim frequency by portfolio segment.
- Calculate claim-to-premium ratio.
- Compare monthly, quarterly and yearly trends.
- Build an interactive dashboard using Streamlit.
- Generate visual reports for portfolio analysis.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Main programming language |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Plotly | Interactive data visualisation |
| Streamlit | Interactive web dashboard |
| CSV | Dataset storage |
| Visual Studio Code | Development environment |

---

## 📂 Project Structure

```text
Insurance_Trend_Explorer/
│
├── data/
│   ├── insurance_data.csv
│   ├── cleaned_insurance_data.csv
│   ├── valid_insurance_data.csv
│   ├── validation_report.csv
│   └── portfolio_summary.csv
│
├── visualizations/
│
├── app.py
├── clean_data.py
├── validate_data.py
├── analytics.py
├── visualize.py
├── time_analysis.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

*Note: The structure above is the intended project structure. Adjust filenames and folders to match your actual repository.*

---

## 📊 Dataset Description

The project uses a synthetic insurance dataset containing the following attributes:

| Column | Description |
|---|---|
| policy_id | Unique policy identifier |
| policy_type | Insurance category |
| start_date | Policy coverage start date |
| end_date | Policy coverage end date |
| premium | Premium amount |
| claim_count | Number of recorded claims |
| claim_amount | Recorded claim amount |
| claim_status | Claim status |

### Policy Categories

- Health Insurance
- Life Insurance
- Vehicle Insurance
- Property Insurance

The dataset is synthetic and does not contain actual customer insurance records.

---

## ⚙️ Key Features

### 1. Data Cleaning
- Standardisation of policy categories.
- Date format conversion.
- Numerical data conversion.
- Missing-value identification.

### 2. Data Validation
- Checks whether policy end dates precede start dates.
- Identifies invalid premium values.
- Identifies invalid claim amounts.
- Validates claim counts.
- Generates validation reports.

### 3. Portfolio Analytics

The application summarises:

- Total number of policies.
- Total premium.
- Total claim count.
- Total claim amount.
- Average premium.
- Claim frequency.
- Claim-to-premium ratio.

### 4. Claim Frequency

Claim frequency measures the number of recorded claims per policy.

**Formula:**

```text
Claim Frequency =
Total Claim Count / Number of Distinct Policies
```

### 5. Claim-to-Premium Ratio

This metric compares the total recorded claim amount with the total premium.

**Formula:**

```text
Claim-to-Premium Ratio (%) =
(Total Claim Amount / Total Premium) × 100
```

This is a simple descriptive measure, not automatically a formal actuarial loss ratio.

### 6. Time-Based Analysis

The application supports:

- Monthly analysis.
- Quarterly analysis.
- Yearly analysis.

Time-period comparisons are based on policy start dates. They do not represent actual claim occurrence periods.

### 7. Interactive Dashboard

The Streamlit dashboard provides:

- KPI cards.
- Policy-type filters.
- Date filters.
- Portfolio comparison charts.
- Claim status distribution.
- Monthly, quarterly and yearly trends.
- Data validation information.
- CSV download options.

---

## 🚀 Installation and Setup

Follow these steps to run the project locally.

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Insurance-Premium-and-Claim-Trend-Explorer.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Insurance-Premium-and-Claim-Trend-Explorer
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

If you do not have a requirements file yet, install the main dependencies:

```bash
pip install pandas numpy plotly streamlit
```

### Step 6: Run the Data Processing Scripts

Execute the scripts in the following order, if they are part of your project:

```bash
python clean_data.py
```

```bash
python validate_data.py
```

```bash
python analytics.py
```

```bash
python visualize.py
```

```bash
python time_analysis.py
```

### Step 7: Launch the Dashboard

```bash
streamlit run app.py
```

Open the local dashboard in your browser:

```text
http://localhost:8501
```

---

## 📈 Dashboard Preview

Add screenshots of your actual dashboard here.

Example:

```markdown
![Dashboard Overview](screenshots/dashboard.png)
```

Recommended screenshots:

1. Main Dashboard.
2. Portfolio Overview.
3. Premium by Policy Type.
4. Claim Frequency Analysis.
5. Monthly and Quarterly Trends.
6. Data Validation Report.

---

## 🧪 Testing

The application should be tested using the following scenarios:

| Test Case | Expected Result |
|---|---|
| Invalid policy dates | Record flagged |
| Negative premium | Record flagged |
| Negative claim amount | Record flagged |
| Invalid claim count | Record flagged |
| Missing required values | Record identified |
| Zero total premium | Ratio shown as unavailable |
| Valid insurance records | Included in valid portfolio summaries |
| Dashboard filters | Relevant metrics and charts updated |

Actual test results should be recorded after executing the tests.

---

## 🔮 Future Enhancements

- CSV file upload directly through the dashboard.
- PDF and Excel report generation.
- Advanced data quality reporting.
- Additional portfolio comparison features.
- Automated unit and integration testing.
- Claim occurrence date-based trend analysis.
- Improved dashboard design and usability.

---

## ⚠️ Important Limitations

- The project uses synthetic insurance records.
- Results are intended for educational and descriptive analysis.
- Time analysis uses policy start dates.
- Descriptive trends do not establish causation.
- The application does not determine individual coverage, claim approval or eligibility.
- The claim-to-premium ratio should not automatically be interpreted as a formal insurance loss ratio.

---

## 👨‍💻 Developer Information

**Name:** ADITYA PIKNESH JARIWALA

---

## 📜 License

This project is developed for academic and educational purposes.

---

⭐ If you find this project useful, consider giving the repository a star!
