from database import get_connection

email = input("Enter your registered email: ").strip().lower()

conn = get_connection()
cursor = conn.cursor()

cursor.execute(
    "SELECT full_name, email, role FROM users WHERE LOWER(email) = ?",
    (email,)
)

user = cursor.fetchone()

if user:
    print("\nAccount found!")
    print("Name:", user[0])
    print("Email:", user[1])
    print("Role:", user[2])
else:
    print("\nAccount not found.")

conn.close()