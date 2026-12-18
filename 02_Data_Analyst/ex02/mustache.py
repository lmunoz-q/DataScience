import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://lmunoz-q:42@localhost:5432/piscineds"
)

query = """
SELECT price::float AS price
FROM customers
WHERE event_type = 'purchase';
"""

query_avg_basket = """
SELECT
    user_id,
    AVG(basket_price)::float AS avg_basket_price
FROM (
    SELECT
        user_id,
        user_session,
        SUM(price)::float AS basket_price
    FROM customers
    WHERE event_type = 'purchase'
    GROUP BY user_id, user_session
) AS baskets
GROUP BY user_id;
"""

df = pd.read_sql(query, engine)

ret = df["price"].describe()
print(ret.to_string(float_format="{:.2f}".format))

fig1, ax1 = plt.subplots(figsize=(8, 5))
ax1.boxplot(
    df["price"],
    orientation="horizontal"
)
ax1.set_title("Price distribution of purchased items")
ax1.set_xlabel("price in A$")
plt.tight_layout()

df_basket = pd.read_sql(query_avg_basket, engine)
ret_basket = df_basket["avg_basket_price"].describe()
print("\n avg basket price per user")
print(ret_basket.to_string(float_format="{:.2f}".format))

fig2, ax2 = plt.subplots(figsize=(8, 5))

ax2.boxplot(
    df_basket["avg_basket_price"],
    orientation="horizontal"
)
ax2.set_title("Average Basket Price per User")
ax2.set_xlabel("Average basket price in A$")
plt.tight_layout()

plt.show()
