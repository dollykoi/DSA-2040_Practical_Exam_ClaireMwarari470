"""
Section 2 Task 1: Data Preprocessing & Exploration
----------------------------------------
Dataset: Iris (from scikit-learn)

Steps:
    1. Load Iris dataset into pandas DataFrame.
    2. Simulate & handle missing values.
    3. Normalize numerical features (MinMaxScaler).
    4. Encode target variable (species) into numeric labels.
    5. Display summary statistics & plots:
       - Correlation heatmap
       - Boxplots for each feature
       - Pairplot for feature distribution
    6. Create a train-test split function for reuse in later tasks.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.datasets import load_iris
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from sklearn.model_selection import train_test_split

# -------------------------
# 1. Load dataset
# -------------------------
iris = load_iris()
df = pd.DataFrame(data=iris.data, columns=iris.feature_names)
df["species"] = iris.target_names[iris.target]

# -------------------------
# 2. Simulate & handle missing values
# -------------------------
# Simulate missing values in 5 random rows
np.random.seed(42)
missing_rows = np.random.choice(df.index, size=5, replace=False)
df.loc[missing_rows, "sepal length (cm)"] = np.nan

# Handle missing values by filling with column mean
df["sepal length (cm)"].fillna(df["sepal length (cm)"].mean(), inplace=True)

# -------------------------
# 3. Normalize numerical features
# -------------------------
scaler = MinMaxScaler()
numeric_cols = iris.feature_names
df[numeric_cols] = scaler.fit_transform(df[numeric_cols])

# -------------------------
# 4. Encode target variable
# -------------------------
encoder = LabelEncoder()
df["species_encoded"] = encoder.fit_transform(df["species"])

# -------------------------
# 5. Summary statistics & visualizations
# -------------------------
# Summary statistics
# Save processed dataset so later tasks can reuse without recomputing
df.to_csv("iris_preprocessed.csv", index=False)
print("✅ Saved preprocessed dataset to iris_preprocessed.csv")

# Correlation heatmap
plt.figure(figsize=(8,6))
sns.heatmap(df[numeric_cols + ["species_encoded"]].corr(), annot=True, cmap="coolwarm")
plt.title("Correlation Heatmap")
plt.savefig("iris_correlation_heatmap.png", dpi=300)
plt.close()
print("✅ Saved: iris_correlation_heatmap.png")

# Boxplots
plt.figure(figsize=(10,6))
df[numeric_cols].plot(kind="box")
plt.title("Boxplots of Iris Features (Normalized)")
plt.savefig("iris_boxplots.png", dpi=300)
plt.close()
print("✅ Saved: iris_boxplots.png")

# Pairplot
sns.pairplot(df, vars=numeric_cols, hue="species")
plt.savefig("iris_pairplot.png", dpi=300)
plt.close()
print("✅ Saved: iris_pairplot.png")

# -------------------------
# 6. Train-test split function
# -------------------------
def get_train_test(test_size=0.2, random_state=42):
    """Split dataset into train/test sets."""
    X = df[numeric_cols]
    y = df["species_encoded"]
    return train_test_split(X, y, test_size=test_size, random_state=random_state)

if __name__ == "__main__":
    X_train, X_test, y_train, y_test = get_train_test()
    print(f"Train size: {len(X_train)}, Test size: {len(X_test)}")
