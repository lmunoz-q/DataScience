import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://lmunoz-q:42@localhost:5432/piscineds"
)

# Une fréquence d'achat par client
query_frequency = """
SELECT
    user_id,
    COUNT(DISTINCT user_session) AS frequency
FROM customers
WHERE event_type = 'purchase'
GROUP BY user_id;
"""

# Une dépense totale par client
query_spending = """
SELECT
    user_id,
    SUM(price)::float AS monetary_value
FROM customers
WHERE event_type = 'purchase'
GROUP BY user_id;
"""

df_frequency = pd.read_sql(query_frequency, engine)
df_spending = pd.read_sql(query_spending, engine)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Nombre de commandes selon la fréquence
axes[0].hist(
    df_frequency["frequency"],
    bins=range(0, 41, 1),
    color="lightsteelblue",
    edgecolor="white"
)
axes[0].set_xlim(0, 40)
axes[0].set_title("Nombre de commandes selon la fréquence")
axes[0].set_xlabel("frequency")
axes[0].set_ylabel("customers")

# Dépenses totales par clients
axes[1].hist(
    df_spending["monetary_value"],
    bins=range(0, 241, 20),
    color="lightsteelblue",
    edgecolor="white"
)
axes[1].set_xlim(0, 240)
axes[1].set_title("Dépenses des clients")
axes[1].set_xlabel("monetary value in A")
axes[1].set_ylabel("customers")

plt.tight_layout()
plt.show()

