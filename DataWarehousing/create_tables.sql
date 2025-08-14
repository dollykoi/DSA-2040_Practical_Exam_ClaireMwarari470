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
