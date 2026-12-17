import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://lmunoz-q:42@localhost:5432/piscineds")

query = """
SELECT
    user_id,
    SUM(price)::float AS total_spent,
    COUNT(DISTINCT user_session) AS number_of_orders,
    AVG(price)::float AS avg_item_price
FROM customers
WHERE event_type = 'purchase'
GROUP BY user_id;
"""

df = pd.read_sql(query, engine)

# Variables utilisées pour comparer les clients
X = df[["total_spent", "number_of_orders", "avg_item_price"]]

# Mise à l'échelle : les variables auront des échelles comparables
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Calcul de l'inertie pour k allant de 1 à 10
wcss = []
for k in range(1, 11):
    kmeans = KMeans(
        n_clusters=k,
        init="k-means++",
        random_state=42,
        n_init=10
    )
    kmeans.fit(X_scaled)
    wcss.append(kmeans.inertia_)

# Graphique de la méthode du coude
plt.figure(figsize=(10, 6))
plt.plot(range(1, 11), wcss, marker="o", linestyle="--")
plt.title("Méthode du coude")
plt.xlabel("Nombre de clusters (k)")
plt.ylabel("Inertie (WCSS)")
plt.xticks(range(1, 11))
plt.grid(True)
plt.show()
