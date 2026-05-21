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

fig1, ax1 = plt.subplots(figsize=(6, 6))
ax1.bar(
    df["number_of_customers"],
    df["frequency"]
)
plt.tight_layout()

plt.show()
