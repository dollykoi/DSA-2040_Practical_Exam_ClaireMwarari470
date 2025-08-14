-- ============================================================
-- OLAP-STYLE ANALYSIS QUERIES FOR RETAIL DATA WAREHOUSE
-- Section 1 Task 3
-- ============================================================

-- ---------------------------
-- 1. Roll-up: Total Sales by Country and Quarter
-- ---------------------------
-- Purpose: Summarize sales at a higher aggregation level to spot
--          seasonal patterns and country-level performance.
-- Notes:
--   - Join SalesFact -> CustomerDim to get Country per customer.
--   - Join SalesFact -> TimeDim on Date to get Quarter.
--   - Use SUM(TotalSales) as the additive measure.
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
-- Purpose: Move from a higher level (country) into finer detail
--          (month) for a specific slice (UK) to pinpoint trends.
-- Notes:
--   - Focus on 'UK' but can change to any country present.
--   - Group by Year, Month to see within-year monthly patterns.
SELECT
    t.Year,
    t.Month,
    SUM(s.TotalSales) AS TotalSales
FROM SalesFact s
JOIN CustomerDim c ON s.CustomerID = c.CustomerID
JOIN TimeDim     t ON s.Date = t.Date
WHERE c.Country = 'UK'
GROUP BY t.Year, t.Month
ORDER BY t.Year, t.Month;

-- ---------------------------
-- 3. Slice: Total Sales for Electronics Category
-- ---------------------------
-- Purpose: Isolate a single category "slice" to evaluate its
--          contribution without other categories in the mix.
-- Notes:
--   - Requires ProductDim.Category to be defined during ETL.
--   - Change 'Electronics' to any existing category if needed.
SELECT
    p.Category,
    SUM(s.TotalSales) AS TotalSales
FROM SalesFact s
JOIN ProductDim p ON s.StockCode = p.StockCode
WHERE p.Category = 'Electronics'
GROUP BY p.Category;
