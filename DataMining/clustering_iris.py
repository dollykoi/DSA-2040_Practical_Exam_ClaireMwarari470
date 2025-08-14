"""
Section 2 Task 2: Clustering on Iris Dataset
----------------------------------
This script:
- Loads the already preprocessed dataset from Preprocessing Task saved file.
- Runs KMeans clustering with k=3 and compares with k=2, k=4.
- Plots the Elbow Method curve and a scatter plot for k=3 clusters.
- Output files are prefixed with 'clustering_' to avoid overwriting.
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans

# -------------------------
# 1. Load normalized dataset from Preprocessing Task CSV
# -------------------------
# Preprocessing Task should have saved 'iris_preprocessed.csv'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "iris_preprocessed.csv")

df = pd.read_csv(csv_path)
X = df.drop(columns=["species", "species_encoded"])

# -------------------------
# 2. Run KMeans clustering with k=3
# -------------------------
kmeans3 = KMeans(n_clusters=3, random_state=42, n_init=10)
clusters3 = kmeans3.fit_predict(X)

# -------------------------
# 3. Compare with k=2 and k=4
# -------------------------
kmeans2 = KMeans(n_clusters=2, random_state=42, n_init=10).fit(X)
kmeans4 = KMeans(n_clusters=4, random_state=42, n_init=10).fit(X)

print("Inertia (lower is better):")
print(f" k=2: {kmeans2.inertia_:.2f}")
print(f" k=3: {kmeans3.inertia_:.2f}")
print(f" k=4: {kmeans4.inertia_:.2f}")

# -------------------------
# 4. Elbow method
# -------------------------
inertias = []
K_range = range(1, 8)
for k in K_range:
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    model.fit(X)
    inertias.append(model.inertia_)

plt.figure(figsize=(6,4))
plt.plot(K_range, inertias, marker='o')
plt.title("Elbow Method for Optimal k")
plt.xlabel("Number of Clusters (k)")
plt.ylabel("Inertia")
plt.savefig("clustering_iris_kmeans_elbow.png", dpi=300)
plt.close()
print("✅ Saved: clustering_iris_kmeans_elbow.png")

# -------------------------
# 5. Scatter plot for k=3 clusters
# -------------------------
plt.figure(figsize=(6,5))
plt.scatter(X.iloc[:, 0], X.iloc[:, 1], c=clusters3, cmap='viridis', s=50)
plt.scatter(kmeans3.cluster_centers_[:, 0], kmeans3.cluster_centers_[:, 1],
            c='red', marker='X', s=200, label='Centroids')
plt.xlabel(X.columns[0])
plt.ylabel(X.columns[1])
plt.title("KMeans Clusters (k=3)")
plt.legend()
plt.savefig("clustering_iris_kmeans_clusters.png", dpi=300)
plt.close()
print("✅ Saved: clustering_iris_kmeans_clusters.png")
