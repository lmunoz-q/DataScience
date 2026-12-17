import pandas as pd
import matplotlib.pyplot as plt

from sqlalchemy import create_engine
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


# Connexion à la base de données
engine = create_engine("postgresql+psycopg2://lmunoz-q:42@localhost:5432/piscineds")

# Une ligne par client ayant effectué au moins un achat
query = """
SELECT
    user_id,
    SUM(price)::float AS total_spent,
    COUNT(DISTINCT user_session) AS number_of_orders,
    AVG(price)::float AS avg_item_price,
    MAX(DATE(event_time)) - MIN(DATE(event_time)) AS customer_lifetime_days
FROM customers
WHERE event_type = 'purchase'
GROUP BY user_id;
"""

df = pd.read_sql(query, engine)

if df.empty:
    raise ValueError("Aucun achat trouvé dans la table customers.")


# Variables utilisées pour former les groupes
features = [
    "total_spent",
    "number_of_orders",
    "avg_item_price",
    "customer_lifetime_days",
]

X = df[features].fillna(0)


# Normalisation : met les variables sur des échelles comparables
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)


# K-means : création de 4 groupes de clients
kmeans = KMeans(
    n_clusters=4,
    init="k-means++",
    random_state=42,
    n_init=10,
)

df["cluster"] = kmeans.fit_predict(X_scaled)


# Profils médians des groupes
profil = df.groupby("cluster")[features].median()

print("Profil médian des clients par cluster :")
print(profil.round(2))


# Graphique 1 : dépenses totales et nombre de commandes
plt.figure(figsize=(10, 6))
scatter = plt.scatter(
    df["total_spent"],
    df["number_of_orders"],
    c=df["cluster"],
    cmap="viridis",
    alpha=0.6,
)

plt.title("Segmentation des clients : dépenses et commandes")
plt.xlabel("Dépenses totales (A$)")
plt.ylabel("Nombre de commandes")
plt.colorbar(scatter, label="Cluster")
plt.grid(True)
plt.tight_layout()


# Graphique 2 : prix moyen des articles et durée de vie du client
plt.figure(figsize=(10, 6))
scatter = plt.scatter(
    df["avg_item_price"],
    df["customer_lifetime_days"],
    c=df["cluster"],
    cmap="viridis",
    alpha=0.6,
)

plt.title("Segmentation des clients : prix moyen et durée")
plt.xlabel("Prix moyen des articles (A$)")
plt.ylabel("Durée entre premier et dernier achat (jours)")
plt.colorbar(scatter, label="Cluster")
plt.grid(True)
plt.tight_layout()


# Afficher les deux graphiques
plt.show()
