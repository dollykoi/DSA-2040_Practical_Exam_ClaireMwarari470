"""
Section 1 Task 2: ETL Process Implementation
----------------------------------
This script:
1. Generates synthetic retail transaction data (~1000 rows).
2. Cleans and transforms the data.
3. Creates dimension tables: CustomerDim, ProductDim, TimeDim, CountryDim.
4. Creates a SalesFact table (filtered to last 12 months).
5. Loads everything into the existing SQLite star schema (retail_dw.db).

Before running:
- Ensure create_tables.sql has been executed to create the empty schema.
"""

import pandas as pd
import numpy as np
import sqlite3
from faker import Faker
from datetime import datetime, timedelta

# Initialize Faker for generating realistic names and text
fake = Faker()

# For reproducibility: ensure the same random data each run
np.random.seed(42)
Faker.seed(42)


def generate_synthetic_data(n=1000):
    """
    Generate n synthetic retail transactions.
    Columns: InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country.
    """
    countries = ["Kenya", "USA", "UK", "Germany", "Australia", "Canada", "India"]
    customer_ids = [fake.random_int(10000, 99999) for _ in range(100)]  # 100 unique customers
    start_date = datetime(2023, 8, 1)  # earliest transaction date
    end_date = datetime(2025, 8, 1)    # latest transaction date

    rows = []
    for _ in range(n):
        rows.append({
            "InvoiceNo":   f"INV{fake.random_int(1000, 9999)}",
            "StockCode":   f"P{fake.random_int(100, 999)}",
            "Description": f"{fake.word().capitalize()} {fake.word().capitalize()}",
            "Quantity":    np.random.randint(1, 51),  # 1–50 units
            "InvoiceDate": fake.date_between(start_date=start_date, end_date=end_date),
            "UnitPrice":   round(np.random.uniform(1, 100), 2),  # 1–100 currency units
            "CustomerID":  np.random.choice(customer_ids),
            "Country":     np.random.choice(countries)
        })
    return pd.DataFrame(rows)


def run_etl(db_path="retail_dw.db", rows=1000):
    """
    Perform the ETL process:
    - Extract: generate synthetic data
    - Transform: clean, filter, derive new fields, build dimensions
    - Load: append to existing SQLite star schema
    """
    log = {}  # dictionary to store row counts at each stage

    # ------------------ Extract ------------------
    df = generate_synthetic_data(rows)
    log["rows_generated"] = len(df)

    # Remove missing values
    df = df.dropna()

    # Ensure InvoiceDate is datetime type
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    # Remove invalid or nonsensical records
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]

    # Derive TotalSales measure
    df["TotalSales"] = df["Quantity"] * df["UnitPrice"]

    # ------------------ Transform ------------------
    # Filter transactions to last 12 months (relative to 2025-08-12)
    current_date = datetime(2025, 8, 12)
    one_year_ago = current_date - timedelta(days=365)
    df_last_year = df[df["InvoiceDate"] >= one_year_ago].copy()
    log["rows_last_year"] = len(df_last_year)

    # ---- Build dimension tables ----
    # CustomerDim
    customer_dim = (
        df[["CustomerID", "Country"]]
        .drop_duplicates()
        .assign(CustomerName=lambda d: d["CustomerID"].apply(lambda _: fake.name()))
        [["CustomerID", "CustomerName", "Country"]]
    )

    # ProductDim
    product_dim = (
        df[["StockCode", "Description"]]
        .drop_duplicates()
        .assign(Category=lambda d: d["Description"].str.split().str[0])
    )

    # TimeDim — one row per unique date
    time_dim = pd.DataFrame({"Date": sorted(df["InvoiceDate"].dt.date.unique())})
    time_dim["Day"] = pd.to_datetime(time_dim["Date"]).dt.day
    time_dim["Month"] = pd.to_datetime(time_dim["Date"]).dt.month
    time_dim["Quarter"] = pd.to_datetime(time_dim["Date"]).dt.quarter.map(lambda q: f"Q{q}")
    time_dim["Year"] = pd.to_datetime(time_dim["Date"]).dt.year
    # Store Date as ISO string to match FK in SalesFact
    time_dim["Date"] = pd.to_datetime(time_dim["Date"]).dt.strftime("%Y-%m-%d")

    # CountryDim
    country_dim = pd.DataFrame({"Country": df["Country"].unique()})
    country_dim["Region"] = country_dim["Country"].map({
        "Kenya": "Africa",
        "USA": "North America",
        "UK": "Europe",
        "Germany": "Europe",
        "Australia": "Oceania",
        "Canada": "North America",
        "India": "Asia"
    })

    # ---- Build SalesFact table ----
    sales_fact = df_last_year.copy()
    # Convert date for FK match
    sales_fact["Date"] = sales_fact["InvoiceDate"].dt.strftime("%Y-%m-%d")
    # Select only columns that exist in the schema
    sales_fact = sales_fact[[
        "InvoiceNo", "CustomerID", "StockCode", "Date", "Country",
        "Quantity", "UnitPrice", "TotalSales"
    ]]

    # ------------------ Load ------------------
    conn = sqlite3.connect(db_path)

    # Append instead of replace to preserve schema & constraints
    customer_dim.to_sql("CustomerDim", conn, if_exists="append", index=False)
    product_dim.to_sql("ProductDim",  conn, if_exists="append", index=False)
    time_dim.to_sql("TimeDim",        conn, if_exists="append", index=False)
    country_dim.to_sql("CountryDim",  conn, if_exists="append", index=False)
    sales_fact.to_sql("SalesFact",    conn, if_exists="append", index=False)

    conn.close()

    # ------------------ Log summary ------------------
    log.update({
        "CustomerDim_loaded": len(customer_dim),
        "ProductDim_loaded":  len(product_dim),
        "TimeDim_loaded":     len(time_dim),
        "CountryDim_loaded":  len(country_dim),
        "SalesFact_loaded":   len(sales_fact)
    })

    print("ETL log:", log)
    return log


if __name__ == "__main__":
    run_etl()

