import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://lmunoz-q:42@localhost:5432/piscineds"
)

# Graphique 1 : Nombre d'ORDRES par fréquence d'achat
query_orders_by_frequency = """
SELECT
    frequency,
    COUNT(*) AS number_of_orders
FROM (
    SELECT
        user_id,
        COUNT(DISTINCT user_session) AS frequency
    FROM customers
    WHERE event_type = 'purchase'
    GROUP BY user_id
) AS customer_frequency
GROUP BY frequency
ORDER BY frequency;
"""

# Graphique 2 : Dépenses totales par client (Top 50)
query_spent_by_user = """
SELECT
    user_id,
    SUM(price)::float AS total_spent
FROM customers
WHERE event_type = 'purchase'
GROUP BY user_id
ORDER BY total_spent DESC
LIMIT 50;
"""

df_orders = pd.read_sql(query_orders_by_frequency, engine)
df_spent = pd.read_sql(query_spent_by_user, engine)

# Création des graphiques
plt.figure(figsize=(14, 6))

# Graphique 1
plt.subplot(1, 2, 1)
plt.bar(
    df_orders["frequency"],
    df_orders["number_of_orders"],
    color='skyblue'
)
plt.title("Number of orders by purchase frequency")
plt.xlabel("Purchase frequency")
plt.ylabel("Number of orders")
plt.grid(True, axis="y", linestyle="--", alpha=0.5)

# Graphique 2
plt.subplot(1, 2, 2)
plt.bar(
    range(len(df_spent)),
    df_spent["total_spent"],
    color='salmon'
)
plt.title("Total spent by customers")
plt.xlabel("Customer ID")
plt.ylabel("Total spent in Altairian Dollars")
plt.grid(True, axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.show()

