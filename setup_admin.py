import getpass
import hashlib
import sqlite3

from database import get_connection


def hash_password(password, email):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        email.lower().encode(),
        200000
    ).hex()


def setup_admin():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
    if cursor.fetchone()[0] > 0:
        print("An admin account already exists.")
        connection.close()
        return

    print("\n===== TASTE AVENUE ADMIN SETUP =====")

    name = input("Enter admin full name: ").strip()
    email = input("Enter admin email: ").strip().lower()
    password = getpass.getpass("Create admin password: ")
    confirm = getpass.getpass("Confirm admin password: ")

    if not name or not email or len(password) < 8:
        print("Invalid details. Password must be at least 8 characters.")
        connection.close()
        return

    if password != confirm:
        print("Passwords do not match.")
        connection.close()
        return

    try:
        cursor.execute(
            """
            INSERT INTO users
            (full_name, email, password_hash, role)
            VALUES (?, ?, ?, 'admin')
            """,
            (name, email, hash_password(password, email))
        )

        connection.commit()
        print("\nAdmin account created successfully!")

    except sqlite3.IntegrityError:
        print("\nThis email is already registered.")

    finally:
        connection.close()


if __name__ == "__main__":
    setup_admin()