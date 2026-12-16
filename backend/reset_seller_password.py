
import os
import getpass
import mysql.connector

from pathlib import Path
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash


# Load database configuration

load_dotenv(Path(__file__).with_name(".env"))


def reset_seller_password():

    print("=" * 50)
    print("HOMEKART - SELLER PASSWORD RESET")
    print("=" * 50)

    email = input("Enter seller email: ").strip().lower()

    password = getpass.getpass("Enter new password: ")

    confirm_password = getpass.getpass(
        "Confirm new password: "
    )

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

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT user_id, full_name, email, role
            FROM users
            WHERE email = %s
            AND role = 'seller'
            """,
            (email,)
        )

        seller = cursor.fetchone()

        if not seller:

            print("Seller account not found.")
            return

        print("\nSeller found:")
        print("Seller ID:", seller["user_id"])
        print("Name:", seller["full_name"])
        print("Email:", seller["email"])

        confirm = input(
            "Reset this test seller password? (yes/no): "
        ).strip().lower()

        if confirm != "yes":

            print("Password reset cancelled.")
            return

        hashed_password = generate_password_hash(password)

        cursor.execute(
            """
            UPDATE users
            SET password_hash = %s
            WHERE user_id = %s
            AND role = 'seller'
            """,
            (
                hashed_password,
                seller["user_id"]
            )
        )

        connection.commit()

        print("\n" + "=" * 50)
        print("SELLER PASSWORD RESET SUCCESSFULLY")
        print("=" * 50)

        print("Email:", email)
        print("You can now login using your new password.")

    except mysql.connector.Error as error:

        if connection:
            connection.rollback()

        print("Database error:", error)

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":

    reset_seller_password()
