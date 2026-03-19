import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

# Load the dataset
df = pd.read_csv(r"C:\Users\prach\Downloads\archive\sales_data_sample.csv", encoding = "latin1")

# Handling missing values
df.drop(columns = ['ADDRESSLINE2'], inplace = True)
df['STATE'] = df['STATE'].fillna('Unknown')
df['POSTALCODE'] = df['POSTALCODE'].fillna('Not Available')
df['TERRITORY'] = df['TERRITORY'].fillna('Unknown')

# Add revenue column
df['revenue'] = df['QUANTITYORDERED'] * df['PRICEEACH']

# Date handling
df['ORDERDATE'] = pd.to_datetime(df['ORDERDATE'])
df['order_month'] = df['ORDERDATE'].dt.to_period('M').astype(str)
df['YEAR_ID'] = df['ORDERDATE'].dt.year

# Top 5 Products
top_products = df.groupby('PRODUCTLINE')['revenue'].sum().sort_values(ascending=False).head(5)
plt.figure(figsize=(10, 6))
top_products.plot(kind="bar", color="skyblue")
plt.title("Top 5 products by revenue")
plt.xlabel("Product line")
plt.ylabel("Revenue")
plt.tight_layout()
plt.show()

# Top 5 Customers
top_customers = df.groupby('CUSTOMERNAME')['revenue'].sum().sort_values(ascending=False).head(5)
plt.figure(figsize=(10, 6))
top_customers.plot(kind="bar", color="darkblue")
plt.title("Top 5 customers by revenue")
plt.xlabel("Customer name")
plt.ylabel("Revenue")
plt.tight_layout()
plt.show()

# Revenue by country
country_revenue = df.groupby('COUNTRY')['revenue'].sum().sort_values(ascending=False).head()
plt.figure(figsize=(10,6))
country_revenue.plot(kind="bar", color="Pink")
plt.title("Revenue by country")
plt.xlabel("Country")
plt.ylabel("revenue")
plt.tight_layout()
plt.show()

# Yearly trend
yearly_sales = df.groupby('YEAR_ID')['revenue'].sum()
plt.figure(figsize=(10, 6))
yearly_sales.plot(kind = "line", marker = 'o', linestyle = "-", color="Orange")
plt.title("Yearly sales")
plt.xlabel("Year")
plt.ylabel("Revenue")
plt.tight_layout()
plt.show()

# Average order value 
total_revenue = df['revenue'].sum()
total_order = df['ORDERNUMBER'].nunique()
average_order_value = total_revenue/total_order
print(f"Total revenue : {total_revenue:,.2f}")
print(f"Total order : {total_order:,.2f}")
print(f"Avergae order value : {average_order_value:,.2f}")

# Using sql queries
conn = sqlite3.connect("sales.db")  # sqlite connection
df.to_sql("orders", conn, if_exists='replace', index=False)  #Save the dataframe

# Revenue per product line 
query1 = """
SELECT PRODUCTLINE,
    SUM(revenue) AS total_revenue
FROM orders
GROUP BY PRODUCTLINE
ORDER BY total_revenue DESC;
"""
sql_result1 = pd.read_sql(query1, conn)
print(sql_result1)

# Top customers
query2 = """
SELECT CUSTOMERNAME,
    SUM(revenue) AS total_spent
FROM orders
GROUP BY CUSTOMERNAME
ORDER BY total_spent DESC
LIMIT 5;
"""
sql_result2 = pd.read_sql(query2, conn)
print(sql_result2)

# Yearly revenue
query3 = """
SELECT YEAR_ID,
    SUM(revenue) AS yearly_revenue
FROM orders
GROUP BY YEAR_ID
ORDER BY YEAR_ID;
"""
sql_result3 = pd.read_sql(query3, conn)
print(sql_result3)
# Monthly revenue

query4 = """
SELECT order_month,
    SUM(revenue) AS monthly_revenue
FROM ORDERS 
GROUP BY order_month
ORDER BY order_month;
"""
sql_result4 = pd.read_sql(query4, conn)
print(sql_result4)

plt.figure(figsize=(14, 6))
plt.plot(sql_result4['order_month'], sql_result4['monthly_revenue'], marker='o', color='purple')
plt.xticks(rotation=45)
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.tight_layout()
plt.show()

conn.close()