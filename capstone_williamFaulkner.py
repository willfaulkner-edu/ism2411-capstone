# ISM2411 capstone - Accounts Payable ledger analysis
# Author: William Faulkner
# Date: December 2, 2026
# How to Run-
# Open a terminal in `ism2411-capstone` and run `python capstone_williamFaulkner.py` (requires `pandas` and `matplotlib`). It cleans `data/capstone_accounting.csv` into `data/clean_data.csv`, prints the summary stats, and saves the three chart images in `charts/`. You can then view the charts and full findings in `report.pdf`.

# AI Disclosure: Used AI assistance for code structure and step-by-step guidance.
# 1. Which expense_category or vendor has the highest total amount?
# 2. How do amount or days_to_pay compare across department or payment_terms?
# 3. Are there negative amount values (credits/refunds), how many are there, and where do they appear most?

# M13:
# - Column names have spaces or capitals
# - Some values are missing
# - Dates and dollar amounts are stored as text
# - There can be negative amounts
# - Text columns have categories that may have spaces or typos
# - There may be duplicate rows and 9999 values in numeric columns
import pandas as pd

df = pd.read_csv("data/capstone_accounting.csv")
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

for col in df.select_dtypes(include="object").columns:
    print(f"\n--- {col} ---")
    print(df[col].value_counts(dropna=False).head(20))

# Fix column names
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")  # Reason: makes column names lowercase with underscores

# Drop duplicate rows
df = df.drop_duplicates()  # Reason: keeps duplicate rows from messing up totals

# Clean text columns and fix blank text
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype(str).str.strip()  # Reason: trims extra spaces
    df.loc[df[col].isin(["", "nan", "None", "null"]), col] = pd.NA  # Reason: makes blank or null words real missing values
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip().str.lower()  # Reason: keeps uppercase and lowercase versions of the same label from splitting totals
    # Fix spelling typos in expense_category
if "expense_category" in df.columns:
    df["expense_category"] = df["expense_category"].replace({
        "sofware": "software",
        "office suplies": "office supplies",
    })  # Reason: fixes misspelled category names so totals are not split
# Fix date columns
for col in df.columns:
    if "date" in col:
        df[col] = pd.to_datetime(df[col], errors="coerce")  # Reason: turns date text into real dates

# Fix dollar signs, commas, and negative numbers
for col in df.columns:
    if any(k in col for k in ["amount", "total", "cost", "price", "balance", "payment"]):
        df[col] = (
            df[col]
            .astype(str)
            .str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False)
            .str.replace("(", "-", regex=False)
            .str.replace(")", "", regex=False)
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")  # Reason: turns money text into numbers

# Fix 9999 values
for col in df.select_dtypes(include="number").columns:
    df.loc[df[col] == 9999, col] = pd.NA  # Reason: 9999 is just a placeholder number

# Save clean file
df.to_csv("data/clean_data.csv", index=False)  # Reason: saves cleaned data for later steps
print("\nClean shape:", df.shape)
print("Missing values after cleaning:\n", df.isnull().sum())

import os
import matplotlib.pyplot as plt

os.makedirs("charts", exist_ok=True)  # Reason: makes sure the charts folder exists before saving images

# Chart 1: Total amount by expense_category
cat_totals = df.groupby("expense_category")["amount"].sum().sort_values(ascending=False)  # Reason: groups spending by category to see where money goes
print("\nTotal amount by expense_category:\n", cat_totals)

plt.figure(figsize=(8, 5))
cat_totals.head(10).plot(kind="bar")
plt.title("Top Expense Categories by Total Amount")
plt.xlabel("Expense Category")
plt.ylabel("Total Amount ($)")
plt.tight_layout()
plt.savefig("charts/top_expense_categories.png")  # Reason: saves chart as a PNG for the report and repo
plt.close()


# Chart 2: Total amount by department
if "department" in df.columns:
    dept_totals = df.groupby("department", dropna=False)["amount"].sum().sort_values(ascending=False)  # Reason: compares total spend across departments including missing labels
    print("\nTotal amount by department:\n", dept_totals)

    plt.figure(figsize=(8, 5))
    dept_totals.head(10).plot(kind="bar")
    plt.title("Top Departments by Total Amount")
    plt.xlabel("Department")
    plt.ylabel("Total Amount ($)")
    plt.tight_layout()
    plt.savefig("charts/spend_by_department.png")  # Reason: saves department spend chart for the report and repo
    plt.close()

    # Print percentage of total spend for the top expense category
category_totals = df.groupby("expense_category")["amount"].sum().sort_values(ascending=False)
top_category = category_totals.index[0]
top_category_pct = (category_totals.iloc[0] / df["amount"].sum()) * 100
print(f"\nTop category: {top_category} (${category_totals.iloc[0]:,.2f}, {top_category_pct:.2f}% of total spend)")

# Chart 3: Negative amount transactions by expense category 
neg_df = df[df["amount"] < 0]
neg_counts = neg_df["expense_category"].value_counts()

plt.figure(figsize=(8, 5))
neg_counts.plot(kind="bar")
plt.title("Negative Amount Transactions by Expense Category")
plt.xlabel("Expense Category")
plt.ylabel("Number of Negative Transactions")
plt.tight_layout()
plt.savefig("charts/negative_amounts_by_category.png", dpi=150, bbox_inches="tight")  # Reason: saves negative amount chart
plt.close()