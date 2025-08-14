"""
Section 2 Task 3: Classification & Association Rules
===========================================
This script completes the final two tasks of Section 2:

PART A: Classification
-----------------------
- Load the preprocessed Iris dataset from Task 4.
- Train and evaluate two classifiers:
    1. Decision Tree Classifier
    2. K-Nearest Neighbors (KNN)
- Compare performance using accuracy and classification reports.

PART B: Association Rules
-------------------------
- Generate synthetic transaction data (basket of products per transaction).
- Convert to one-hot encoded format.
- Use the Apriori algorithm to find frequent itemsets.
- Generate association rules from frequent itemsets.
- Save results to CSV for submission.

Output Files:
-------------
- classification_report.txt
- frequent_itemsets.csv
- association_rules.csv
"""

import os
import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, accuracy_score
from mlxtend.frequent_patterns import apriori, association_rules

# -------------------------
# 1. Load preprocessed Iris dataset
# -------------------------
# Determine the folder where this script is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Build full path to the CSV (from Task 4 output)
csv_path = os.path.join(BASE_DIR, "iris_preprocessed.csv")

# Read CSV into DataFrame
df = pd.read_csv(csv_path)

# Separate features (X) and target (y)
X = df.drop(columns=["species", "species_encoded"])
y = df["species_encoded"]

# -------------------------
# 2. Split data into train/test sets
# -------------------------
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -------------------------
# PART A: Classification
# -------------------------

# --- Decision Tree Classifier ---
dt = DecisionTreeClassifier(random_state=42)
dt.fit(X_train, y_train)
y_pred_dt = dt.predict(X_test)

# --- K-Nearest Neighbors (KNN) ---
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(X_train, y_train)
y_pred_knn = knn.predict(X_test)

# --- Evaluation ---
dt_accuracy = accuracy_score(y_test, y_pred_dt)
knn_accuracy = accuracy_score(y_test, y_pred_knn)

report_text = []
report_text.append("=== Classification Results (Iris Dataset) ===\n")
report_text.append(f"Decision Tree Accuracy: {dt_accuracy:.2f}\n")
report_text.append(classification_report(y_test, y_pred_dt))
report_text.append("\n")
report_text.append(f"KNN Accuracy: {knn_accuracy:.2f}\n")
report_text.append(classification_report(y_test, y_pred_knn))

# Save report to file
report_path = os.path.join(BASE_DIR, "classification_report.txt")
with open(report_path, "w") as f:
    f.writelines(report_text)

print(f"✅ Saved classification report to {report_path}")

# -------------------------
# PART B: Association Rules
# -------------------------

# --- Generate synthetic transaction data ---
np.random.seed(42)
products = ["Milk", "Bread", "Butter", "Cheese", "Eggs", "Jam"]
n_transactions = 20
transactions = []

for _ in range(n_transactions):
    # Pick between 2 and 5 random products for each transaction
    basket = np.random.choice(products, size=np.random.randint(2, 5), replace=False)
    transactions.append(basket.tolist())

# --- Convert transactions to one-hot encoded DataFrame ---
# Each row = a transaction, each column = product, True if bought
df_trans = pd.DataFrame([
    {item: (item in basket) for item in products} for basket in transactions
])

# --- Find frequent itemsets using Apriori ---
freq_items = apriori(df_trans, min_support=0.2, use_colnames=True)

# --- Generate association rules ---
rules = association_rules(freq_items, metric="lift", min_threshold=1.0)
rules = rules.sort_values("lift", ascending=False)

# --- Save outputs ---
freq_path = os.path.join(BASE_DIR, "frequent_itemsets.csv")
rules_path = os.path.join(BASE_DIR, "association_rules.csv")

freq_items.to_csv(freq_path, index=False)
rules.to_csv(rules_path, index=False)

print(f"✅ Saved frequent itemsets to {freq_path}")
print(f"✅ Saved association rules to {rules_path}")
