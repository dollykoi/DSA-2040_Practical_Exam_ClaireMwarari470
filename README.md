# DSA 2040 Practical Exam — Data Warehousing & Data Mining

This repository contains my complete submission for the **DSA 2040 US 2025 End Semester Practical Exam**.  
It is organized exactly by the exam sections and tasks, with runnable scripts, SQL, generated datasets, database files, and exported visuals.

> This README is intentionally **detailed** to satisfy the rubric's request for explanations. It embeds code chunks from the project files and references images saved under `images/`.

---

## 📁 Project Structure (key files)

```
DataWarehousing/
  create_tables.sql
  etl_retail.py
  OLAP_queries.sql
  OLAP_queries_report.pdf
  query_visualisation.py
  retail_dw.db

DataMining/
  preprocessing_iris.py
  clustering_iris.py
  association rules.csv
  classification_report.txt
  mining_iris_basket.py
  frequent_itemsets.csv
  iris_preprocessed.csv
  clustering_report.pdf

images/
  section1/
    star_schema.png
    ETL_log_summary.png
    sales_by_country_quarter_hbar.png
  section2/
    PreprocessingIris/
      iris_correlation_heatmap.png
      iris_boxplots.png
      iris_pairplot.png
    ClusteringIris/
      clustering_iris_kmeans_elbow.png
      clustering_iris_kmeans_clusters.png
      inertia_kmeans_results.png

```

---

# Section 1: Data Warehousing (50 marks)

## Task 1: Data Warehouse Design (Star Schema)

**Schema choice (Star vs. Snowflake — 2–3 sentences):**  
I chose a **star schema** because denormalized dimensions keep OLAP queries short and fast (fewer joins), which is ideal for ad‑hoc analytics and dashboards. A **snowflake** would normalize dimensions into multiple related tables; that can reduce duplication but **adds join complexity** and typically **slower queries**, which is not necessary for our dataset scale or the exam’s roll‑up/drill‑down/slice tasks.

**Fact & Dimensions:**  
- **Fact**: `SalesFact(SaleID, InvoiceNo, CustomerID, StockCode, Date, Country, Quantity, UnitPrice, TotalSales)`  
- **Dims**: `CustomerDim(CustomerID, CustomerName, Country)`, `ProductDim(StockCode, Description, Category)`, `TimeDim(Date, Day, Month, Quarter, Year)`, `CountryDim(Country, Region)`

**Diagram:**  
![Star Schema](images/section1/star_schema.png)

### Explanations for `create_tables.sql` (key snippets)

```sql
-- create_tables.sql
-- ========================================================
-- STAR SCHEMA DESIGN FOR RETAIL DATA WAREHOUSE
-- Section 1 Task 1
-- ========================================================

-- ---------------------------
-- Drop existing tables (safe reset)
-- ---------------------------
DROP TABLE IF EXISTS SalesFact;
DROP TABLE IF EXISTS CustomerDim;
DROP TABLE IF EXISTS ProductDim;
DROP TABLE IF EXISTS TimeDim;
DROP TABLE IF EXISTS CountryDim;

-- ---------------------------
-- Customer Dimension
-- ---------------------------
CREATE TABLE CustomerDim (
    CustomerID   INTEGER PRIMARY KEY,  -- Unique customer identifier
    CustomerName TEXT,                 -- Full name of customer
    Country      TEXT                   -- Country of residence (links to CountryDim)
);

-- ---------------------------
-- Product Dimension
-- ---------------------------
CREATE TABLE ProductDim (
    StockCode   TEXT PRIMARY KEY,       -- Unique product identifier
    Description TEXT,                   -- Product description
    Category    TEXT                    -- Product category (e.g., Electronics)
);

-- ---------------------------
-- Time Dimension
-- ---------------------------
CREATE TABLE TimeDim (
    Date    TEXT PRIMARY KEY,           -- 'YYYY-MM-DD' format
    Day     INTEGER,                    -- Day of month
    Month   INTEGER,                    -- Month number
    Quarter TEXT,                        -- 'Q1', 'Q2', etc.
    Year    INTEGER                      -- Year
);

-- ---------------------------
-- Country Dimension
-- ---------------------------
CREATE TABLE CountryDim (
    Country TEXT PRIMARY KEY,           -- Country name
    Region  TEXT                        -- Region/continent
);

-- ---------------------------
-- Sales Fact Table
-- ---------------------------
CREATE TABLE SalesFact (
    SaleID     INTEGER PRIMARY KEY AUTOINCREMENT,
    InvoiceNo  TEXT,           -- Invoice identifier (degenerate dimension)
    CustomerID INTEGER,        -- FK -> CustomerDim
    StockCode  TEXT,           -- FK -> ProductDim
    Date       TEXT,           -- FK -> TimeDim
    Country    TEXT,           -- FK -> CountryDim
    Quantity   INTEGER,        -- Units sold
    UnitPrice  REAL,           -- Price per unit
    TotalSales REAL,           -- Derived measure: Quantity * UnitPrice

    FOREIGN KEY (CustomerID) REFERENCES CustomerDim(CustomerID),
    FOREIGN KEY (StockCode)  REFERENCES ProductDim(StockCode),
    FOREIGN KEY (Date)       REFERENCES TimeDim(Date),
    FOREIGN KEY (Country)    REFERENCES CountryDim(Country)
);

```

- `CustomerDim`, `ProductDim`, `TimeDim`, `CountryDim` are **lookup tables** with descriptive attributes (denormalized).  
- `SalesFact` stores **measures** (`Quantity`, `UnitPrice`, `TotalSales`) and **foreign keys** to each dimension.  
- We keep `Date` as ISO `'YYYY-MM-DD'` so it **joins 1:1** with `TimeDim.Date` and is human‑readable.
- `Country` is present both in `CustomerDim` (who bought) and `SalesFact` (where sold) to support either viewpoint and allow an FK to `CountryDim` for region‑level analysis.

---

## Task 2: ETL Process Implementation

**Overview:** We generate ~1000 synthetic transactions, clean & transform them, build dimension tables, filter facts to the **last 12 months** (relative to Aug 12, 2025), and load everything into `retail_dw.db`.

**Key Transform & Load snippets from `etl_retail.py`:**

```python
# Generate ~1000 synthetic rows with the exam's columns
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
    start_date = datetime(2023, 8, 
```

**Notes:**  
- Randomness is **seeded** to be reproducible.  
- Dates cover ~2 years; we convert `InvoiceDate` to proper datetime then to ISO `Date` for FKs.

```python
# Compute derived measures and filter one-year window
1)  # earliest transaction date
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
    log["rows_generated"] = len
```

- `TotalSales = Quantity * UnitPrice` is our **additive** metric for OLAP aggregates.  
- We remove invalid rows (`Quantity <= 0` or `UnitPrice <= 0`).  
- We keep only records within **last 365 days** for a realistic fact table size.

```python
# Build TimeDim, ProductDim, CustomerDim, CountryDim
(df)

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
    country_dim["Regio
```

- `TimeDim` derives `Day`, `Month`, `Quarter`, `Year` from unique calendar dates (ensures 1:1 with fact `Date`).  
- `ProductDim.Category` is derived as a **simple first word** of Description; enough to support the **slice** query.  
- `CountryDim` maps countries to regions (e.g., UK/Germany → Europe).

```python
# Load to SQLite (append; preserve schema & FKs)
n"] = country_dim["Country"].map({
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
```

- We **append** to avoid dropping schema/constraints; when re‑running during dev, you may clear tables first to prevent PK collisions.  
- Loaded tables: `CustomerDim`, `ProductDim`, `TimeDim`, `CountryDim`, `SalesFact`.

**ETL Visuals/Log:**  
![ETL Log Summary](images/section1/ETL_log_summary.png)

Run ETL:
```bash
python DataWarehousing/etl_retail.py
```

---

## Task 3: OLAP Queries & Analysis

We include the **three OLAP queries** and explain what each does. Full SQL lives in `DataWarehousing/OLAP_queries.sql` (and `OLAP_queries_annotated.sql` for inline commentary).

### 1. Roll‑up: Total Sales by Country and Quarter

```sql
-- ============================================================
-- OLAP-STYLE ANALYSIS QUERIES FOR RETAIL DATA WAREHOUSE
-- Section 1 Task 3
-- ============================================================

-- ---------------------------
-- 1. Roll-up: Total Sales by Country and Quarter
-- ---------------------------
-- Purpose:
--   Summarize sales at the Country and Quarter level.
--   Uses CustomerDim to get country for each customer,
--   and TimeDim to group by quarter.
SELECT
    c.Country,
    t.Quarter,
    SUM(s.TotalSales) AS TotalSales
FROM SalesFact s
JOIN CustomerDim c ON s.CustomerID = c.CustomerID
JOIN TimeDim     t ON s.Date = t.Date
GROUP BY c.Country, t.Quarter
ORDER BY c.Country, t.Quarter;

-- ---------------------------
-- 2. Drill-down: UK Sales by Year and Month
-- ---------------------------
-- Purpose:
--   Focus on a single country (UK) and break sales down to monthly detail.
SELECT
    t.Year,
    t.Month,
    SUM(s.TotalSales) AS TotalSales
FROM SalesFact s
J
```

- **Joins**: `SalesFact → CustomerDim` (country), `SalesFact → TimeDim` (quarter).  
- **Aggregate**: `SUM(TotalSales)`; **Group By**: `Country, Quarter`.  
- **Use**: Compare seasonal performance across markets.

**Visualization:**  
![Sales by Country & Quarter](images/section1/sales_by_country_quarter_hbar.png)

### 2. Drill‑down: UK Sales by Month

```sql
OIN CustomerDim c ON s.CustomerID = c.CustomerID
JOIN TimeDim     t ON s.Date = t.Date
WHERE c.Country = 'UK'
GROUP BY t.Year, t.Month
ORDER BY t.Year, t.Month;

-- ---------------------------
-- 3. Slice: Total Sales for Electronics Category
-- ---------------------------
-- Purpose:
--   Isolate sales only for products in the 'Electronics' category.
SELECT
    p.Category,
    SUM(s.TotalSales) AS TotalSales
FROM SalesFact s
JOIN ProductDim p ON s.StockCode = p.StockCode
WHERE p.Category = 'Electronics'
GROUP BY p.Category;

```

- Focuses on a **single country** (UK) and breaks down by `Year, Month`.  
- Use it to spot **promo spikes** or **seasonal troughs** for targeted actions.

### 3. Slice: Category = 'Electronics'

```sql

```

- Filters the cube to a **single category** (“slice”) to assess category contribution.  
- If synthetic data lacks 'Electronics', substitute a category returned by `SELECT DISTINCT Category FROM ProductDim;`

**PDF Report:** `reports/Section1_Task3_OLAP_Report.pdf` — contains the queries, tables of results, the visual above, and a 200–300 word analysis.

---

# Section 2: Data Mining (50 marks)

## Task 1: Preprocessing & Exploration (Iris)

- Handle NaNs (simulated), **Min‑Max normalize** numeric features, encode species labels.  
- Export summary stats and visuals: correlation heatmap, boxplots, pairplot.

**Key visuals:**  
![Correlation Heatmap](images/section2/PreprocessingIris/iris_correlation_heatmap.png)  
![Boxplots](images/section2/PreprocessingIris/iris_boxplots.png)  
![Pairplot](images/section2/PreprocessingIris/iris_pairplot.png)

Run:
```bash
python DataMining/preprocessing_iris.py
```

---

## Task 2: Clustering (K‑Means)

We cluster the normalized Iris features using **K‑Means**. We evaluate `k = 2..7` (elbow) and present **k=3** results (the natural grouping).

**Visualizations:**  
![Elbow Curve](images/section2/ClusteringIris/clustering_iris_kmeans_elbow.png)  
![KMeans Clusters](images/section2/ClusteringIris/clustering_iris_kmeans_clusters.png)  
![Inertia Comparison](images/section2/ClusteringIris/inertia_kmeans_results.png)

**Detailed analysis (summary):**  
- The **elbow** typically appears near **k=3**, consistent with the three Iris species. Post‑elbow improvements in inertia diminish, indicating limited benefit in extra clusters.  
- The **cluster scatter** shows distinct separation for at least one species (commonly *Setosa*), while the other two (*Versicolor*, *Virginica*) can exhibit some overlap — reflecting biological similarity.  
- **Centroids** indicate typical measurements per cluster; practitioners can map clusters to species by comparing centroid coordinates to class means.  
- See the full PDF report: `reports/Section2_Task2_Clustering_Report.pdf`.

Run:
```bash
python DataMining/clustering_iris.py
```

---

## Task 3: Classification & Association Rules

**Classification:** Compare **Decision Tree** vs **KNN (k=5)** on normalized Iris features; report accuracy and full classification report.  
**Association Rules:** Generate synthetic market baskets; run **Apriori** to find **frequent itemsets** and **association rules** (sorted by lift).

Outputs:
- `task6_classification_report.txt`  
- `task6_frequent_itemsets.csv`, `task6_association_rules.csv`

Run:
```bash
python DataMining/mining_iris_basket.py
```

---

##  Environment & How to Run

Install requirements:
```bash
pip install pandas numpy matplotlib seaborn scikit-learn faker mlxtend reportlab
```

Suggested run order:
```bash
# Section 1
python DataWarehousing/run_sql_schema.py
python DataWarehousing/etl_retail.py
python DataWarehousing/query_visualisation.py

# Section 2
python DataMining/preprocessing_iris.py
python DataMining/clustering_iris.py
python DataMining/mining_iris_basket.py
```


---

**Author:** Claire Mwarari  
**Course:** DSA 2040 — US 2025 End Semester Practical Exam
