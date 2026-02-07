import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="aibtdb"
    )

def fetch_blood_banks(city, blood_group):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT title, address, city, blood_group, quantity
        FROM blood_banks
        WHERE city=%s AND blood_group=%s AND quantity > 0
        ORDER BY quantity DESC
    """

    cursor.execute(query, (city, blood_group))
    results = cursor.fetchall()

    conn.close()
    return results
