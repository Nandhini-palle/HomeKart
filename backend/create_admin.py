
import os
import getpass
import mysql.connector

from pathlib import Path
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash


load_dotenv(
    Path(__file__).with_name(".env")
)


def create_admin():

    print("\n==============================")
    print("HOMEKART ADMIN ACCOUNT SETUP")
    print("==============================")

    name = input("Enter admin name: ").strip()

    email = input("Enter admin email: ").strip().lower()

    password = getpass.getpass(
        "Enter admin password: "
    )

    confirm_password = getpass.getpass(
        "Confirm admin password: "
    )

    if not name or not email or "@" not in email:
        print("Enter a valid name and email.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    connection = None
    cursor = None

    try:

        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3307")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database="homekart",
            charset="utf8mb4"
        )

        cursor = connection.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():

            print("This email is already registered.")
            print("Use a separate administrator email.")
            return

        password_hash = generate_password_hash(
            password
        )

        cursor.execute(
            """
            INSERT INTO users
            (
                full_name,
                email,
                password_hash,
                role
            )
            VALUES (%s, %s, %s, %s)
            """,
            (
                name,
                email,
                password_hash,
                "admin"
            )
        )

        connection.commit()

        print("\n==============================")
        print("ADMIN ACCOUNT CREATED")
        print("==============================")

        print("Admin name:", name)
        print("Admin email:", email)
        print("Role: admin")

    except mysql.connector.Error as error:

        if connection is not None:
            connection.rollback()

        print("Database error:", error)

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":

    create_admin()
