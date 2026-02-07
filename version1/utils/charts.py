import pandas as pd
import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="aibtdb"
    )

def daily_summary(email):
    db = get_db_connection()
    query = """
        SELECT tr_date, category, SUM(amount) AS total
        FROM transactions
        WHERE email=%s
        GROUP BY tr_date, category
        ORDER BY tr_date
    """
    df = pd.read_sql(query, db, params=[email])
    db.close()

    pivot = df.pivot(index='tr_date', columns='category', values='total').fillna(0)
    pivot.reset_index(inplace=True)

    return pivot
