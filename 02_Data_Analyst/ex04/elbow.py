import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://lmunoz-q:42@localhost:5432/piscineds")

# Récupération des données pour le clustering
query = """
SELECT
    user_id,
    SUM(price)::float AS total_spent,
    COUNT(*) AS number_of_orders,
    AVG(price)::float AS avg_order_value
FROM customers
WHERE event_type = 'purchase'
GROUP BY user_id;
"""

df = pd.read_sql(query, engine)

# Normalisation des données
X = df[["total_spent", "number_of_orders", "avg_order_value"]]

# Calcul de l'Elbow Method
wcss = []
for i in range(1, 11):
    kmeans = KMeans(n_clusters=i, init='k-means++', random_state=42)
    kmeans.fit(X)
    wcss.append(kmeans.inertia_)

# Graphique de l'Elbow Method
plt.figure(figsize=(10, 6))
plt.plot(range(1, 11), wcss, marker='o', linestyle='--')
plt.title('Elbow Method for Optimal Number of Clusters')
plt.xlabel('Number of Clusters')
plt.ylabel('WCSS (Within-Cluster Sum of Squares)')
plt.grid(True)
plt.show()

# Explication du choix
print("Choix du nombre de clusters :")
print("- Le 'coude' se situe généralement entre 3 et 5 clusters.")
print("- Ici, on choisit 4 clusters pour équilibrer la granularité et la simplicité.")

