
import mysql.connector
from getpass import getpass

connection = None
cursor = None

try:
    connection = mysql.connector.connect(
        host="localhost",
        port=3307,
        user="root",
        password=getpass("Enter MySQL Password: "),
        database="homekart"
    )

    print("SUCCESS: MySQL connected!")

    cursor = connection.cursor()

    tables = [
        "categories",
        "subcategories",
        "users",
        "businesses",
        "business_locations",
        "products",
        "discounts",
        "orders",
        "payments"
    ]

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
        count = cursor.fetchone()[0]
        print(f"{table}: {count}")

except mysql.connector.Error as error:
    print("Database error:", error)

finally:
    if cursor is not None:
        cursor.close()

    if connection is not None and connection.is_connected():
        connection.close()
        print("Database connection closed.")