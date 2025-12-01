import psycopg2

conn = psycopg2.connect(
    dbname="bestglobeshop",
    user="postgres",          # replace with your PostgreSQL user
    password="admin@123", # replace with your PostgreSQL password
    host="127.0.0.1",
    port="5432"
)
print("Connected!")
conn.close()
