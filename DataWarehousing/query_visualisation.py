"""
Section 1 Task 3: OLAP Queries Visualisation
------------------
Purpose:
    Visualize OLAP 'Roll-up' query (Total Sales by Country & Quarter)
    as a grouped horizontal bar chart.

Steps:
    1. Connect to retail_dw.db
    2. Run the Roll-up query from olap_queries.sql
    3. Pivot the results for grouped plotting
    4. Save chart as PNG
    5. Display the chart
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Connect to database
conn = sqlite3.connect("retail_dw.db")

# Run the Roll-up query
query = """
SELECT c.Country, t.Quarter, SUM(s.TotalSales) AS TotalSales
FROM SalesFact s
JOIN CustomerDim c ON s.CustomerID = c.CustomerID
JOIN TimeDim     t ON s.Date = t.Date
GROUP BY c.Country, t.Quarter
ORDER BY c.Country, t.Quarter;
"""
df = pd.read_sql_query(query, conn)
conn.close()

# Pivot for grouped bar chart
pivot_df = df.pivot(index="Country", columns="Quarter", values="TotalSales").fillna(0)

# Plot horizontal bars
ax = pivot_df.plot(kind="barh", figsize=(11, 6))
ax.set_title("Total Sales by Country and Quarter")
ax.set_xlabel("Total Sales")
ax.set_ylabel("Country")
ax.legend(title="Quarter", bbox_to_anchor=(1.02, 1), loc="upper left")

# Save and show
plt.tight_layout()
plt.savefig("sales_by_country_quarter_hbar.png", dpi=300)
plt.show()
print("✅ Saved: sales_by_country_quarter_hbar.png")

