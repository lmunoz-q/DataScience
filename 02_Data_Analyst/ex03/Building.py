import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://lmunoz-q:42@localhost:5432/piscineds"
)

query = """
SELECT
    frequency,
    COUNT(*) AS number_of_customers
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

df = pd.read_sql(query, engine)

fig1, ax1 = plt.subplots(figsize=(8, 5))
ax1.bar(
    df["frequency"],
    df["number_of_customers"]
)
ax1.set_title("Number of customers by purchase frequency")
ax1.set_xlabel("frequency")
ax1.set_ylabel("number of customers")
ax1.set_axisbelow(True)
ax1.grid(True, axis="y", linestyle="--", linewidth=0.5, alpha=0.5)
plt.tight_layout()

plt.show()
