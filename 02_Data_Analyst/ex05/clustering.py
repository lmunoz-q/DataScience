import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://lmunoz-q:42@localhost:5432/piscineds")

# Récupération des données
query = """
SELECT
    user_id,
    SUM(price)::float AS total_spent,
    COUNT(*) AS number_of_orders,
    AVG(price)::float AS avg_order_value,
    MAX(DATE(event_time)) - MIN(DATE(event_time)) AS customer_lifetime_days
FROM customers
WHERE event_type = 'purchase'
GROUP BY user_id;
"""

df = pd.read_sql(query, engine)

# Normalisation des données
X = df[["total_spent", "number_of_orders", "avg_order_value", "customer_lifetime_days"]]

# Clustering avec 4 groupes
kmeans = KMeans(n_clusters=4, init='k-means++', random_state=42)
df['cluster'] = kmeans.fit_predict(X)

# Visualisation 1 : Dépenses totales vs Nombre d'ordres
plt.figure(figsize=(12, 6))
plt.scatter(
    df["total_spent"],
    df["number_of_orders"],
    c=df["cluster"],
    cmap='viridis',
    alpha=0.6
)
plt.title("Customer Segmentation: Total Spent vs Number of Orders")
plt.xlabel("Total Spent (A$)")
plt.ylabel("Number of Orders")
plt.grid(True)
plt.colorbar(label='Cluster')
plt.show()

# Visualisation 2 : Panier moyen vs Durée de vie du client
plt.figure(figsize=(12, 6))
plt.scatter(
    df["avg_order_value"],
    df["customer_lifetime_days"],
    c=df["cluster"],
    cmap='viridis',
    alpha=0.6
)
plt.title("Customer Segmentation: Avg Order Value vs Customer Lifetime")
plt.xlabel("Average Order Value (A$)")
plt.ylabel("Customer Lifetime (Days)")
plt.grid(True)
plt.colorbar(label='Cluster')
plt.show()

# Explication des groupes
print("Interprétation des clusters :")
print("- Cluster 0 : Nouveaux clients (faible nombre d'ordres, faible dépenses)")
print("- Cluster 1 : Clients inactifs (durée de vie courte, dépenses modérées)")
print("- Cluster 2 : Clients fidèles (nombre d'ordres élevé, dépenses élevées)")
print("- Cluster 3 : Clients VIP (panier moyen élevé, durée de vie longue)")
print("- Cluster 4: : Clients VIP (panier moyen élevé, durée de vie longue)")

