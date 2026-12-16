
# ==========================================
# HOMEKART - ANALYTICS DATABASE CONNECTION
# ==========================================

import os
import mysql.connector

from pathlib import Path
from dotenv import load_dotenv


# Locate the HomeKart project directory

BASE_DIR = Path(__file__).resolve().parent.parent


# Load existing backend environment variables

ENV_FILE = BASE_DIR / "backend" / ".env"

load_dotenv(ENV_FILE)


# ==========================================
# MYSQL DATABASE CONNECTION
# ==========================================

def get_connection():

    connection = mysql.connector.connect(

        host=os.getenv("DB_HOST", "localhost"),

        port=int(os.getenv("DB_PORT", "3307")),

        user=os.getenv("DB_USER", "root"),

        password=os.getenv("DB_PASSWORD", ""),

        database="homekart",

        charset="utf8mb4",

        connection_timeout=10

    )

    return connection


# ==========================================
# TEST DATABASE CONNECTION
# ==========================================

def test_connection():

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection.is_connected():

            print("\n================================")
            print("HOMEKART ANALYTICS CONNECTION")
            print("================================")

            print("MySQL Connected Successfully")

            cursor = connection.cursor()

            cursor.execute("SELECT DATABASE()")

            database = cursor.fetchone()

            print("Database:", database[0])


            # Display available tables

            cursor.execute("SHOW TABLES")

            tables = cursor.fetchall()

            print("\nAVAILABLE TABLES")

            for table in tables:

                print(table[0])


            # Count products

            cursor.execute(
                "SELECT COUNT(*) FROM products"
            )

            print(
                "\nTotal Products:",
                cursor.fetchone()[0]
            )


            # Count registered users

            cursor.execute(
                "SELECT COUNT(*) FROM users"
            )

            print(
                "Total Users:",
                cursor.fetchone()[0]
            )


            # Count businesses

            cursor.execute(
                "SELECT COUNT(*) FROM businesses"
            )

            print(
                "Total Businesses:",
                cursor.fetchone()[0]
            )


            # Count customer orders

            cursor.execute(
                "SELECT COUNT(*) FROM orders"
            )

            print(
                "Total Orders:",
                cursor.fetchone()[0]
            )


            print("\n================================")
            print("DATABASE CONNECTION SUCCESSFUL")
            print("================================")


    except mysql.connector.Error as error:

        print("\nDatabase Connection Failed")

        print("Error:", error)


    finally:

        if cursor is not None:

            cursor.close()

        if connection is not None:

            if connection.is_connected():

                connection.close()

                print("MySQL Connection Closed")


# ==========================================
# RUN CONNECTION TEST
# ==========================================

if __name__ == "__main__":

    test_connection()
