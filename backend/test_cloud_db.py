
import mysql.connector
from pathlib import Path
from getpass import getpass

CA_PATH = (
    Path(__file__).resolve().parent
    / "certs"
    / "isrgrootx1.pem"
)

connection = None
cursor = None

try:
    print("=" * 50)
    print("HOMEKART CLOUD DATABASE TEST")
    print("=" * 50)

    if not CA_PATH.is_file():
        raise FileNotFoundError(
            f"CA certificate not found: {CA_PATH}"
        )

    host = input("Enter TiDB HOST: ").strip()
    username = input("Enter TiDB USERNAME: ").strip()
    password = getpass("Enter TiDB PASSWORD: ")

    if not host.endswith(".tidbcloud.com"):
        raise ValueError("Enter a valid TiDB hostname.")

    connection = mysql.connector.connect(
        host=host,
        port=4000,
        user=username,
        password=password,
        database="homekart",
        ssl_ca=str(CA_PATH),
        ssl_verify_cert=True,
        ssl_verify_identity=True,
        charset="utf8mb4",
        connection_timeout=15
    )

    cursor = connection.cursor()

    print("\nCloud database connected successfully!")

    cursor.execute("SELECT DATABASE()")
    print("Database:", cursor.fetchone()[0])

    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()

    print("Total tables:", len(tables))

    print("\nDATABASE RECORDS")
    print("-" * 40)

    table_names = [
        "categories",
        "subcategories",
        "users",
        "businesses",
        "products",
        "discounts",
        "business_locations",
        "orders"
    ]

    for table in table_names:
        cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
        count = cursor.fetchone()[0]
        print(f"{table:25} : {count}")

    print("-" * 40)
    print("CLOUD DATABASE TEST SUCCESSFUL")

except Exception as error:
    print("\nCONNECTION TEST FAILED")
    print("Error:", error)

finally:
    if cursor is not None:
        cursor.close()

    if connection is not None:
        connection.close()
        print("Database connection closed.")
