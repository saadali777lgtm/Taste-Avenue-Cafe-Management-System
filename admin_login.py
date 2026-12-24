
import tkinter as tk
from tkinter import messagebox
import hashlib
from database import get_connection
from main import AdminDashboard

BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"
DARK = "#351522"


class AdminLogin:
    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue | Admin Login")
        self.root.geometry("950x600")
        self.root.configure(bg=CREAM)
        self.root.resizable(False, False)
        self.build_interface()

    def build_interface(self):
        main = tk.Frame(self.root, bg=WHITE)
        main.place(relx=0.5, rely=0.5, anchor="center",
                   width=760, height=430)

        left = tk.Frame(main, bg=BURGUNDY, width=290)
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        tk.Label(
            left, text="TASTE\nAVENUE",
            font=("Georgia", 28, "bold"),
            bg=BURGUNDY, fg=WHITE
        ).pack(pady=(100, 15))

        tk.Label(
            left, text="Administrator Portal",
            font=("Arial", 12),
            bg=BURGUNDY, fg="#F5DCE3"
        ).pack()

        right = tk.Frame(main, bg=WHITE, padx=40, pady=35)
        right.pack(side="right", fill="both", expand=True)

        tk.Label(
            right, text="Admin Login",
            font=("Arial", 25, "bold"),
            bg=WHITE, fg=BURGUNDY
        ).pack(anchor="w", pady=(35, 8))

        tk.Label(
            right, text="Authorized administrators only",
            font=("Arial", 10),
            bg=WHITE, fg="#777777"
        ).pack(anchor="w", pady=(0, 20))

        tk.Label(
            right, text="Email Address",
            font=("Arial", 10, "bold"),
            bg=WHITE, fg=DARK
        ).pack(anchor="w")

        self.email = tk.Entry(
            right, font=("Arial", 11),
            relief="solid", bd=1
        )
        self.email.pack(fill="x", ipady=7, pady=(5, 12))

        tk.Label(
            right, text="Password",
            font=("Arial", 10, "bold"),
            bg=WHITE, fg=DARK
        ).pack(anchor="w")

        self.password = tk.Entry(
            right, font=("Arial", 11),
            relief="solid", bd=1, show="*"
        )
        self.password.pack(fill="x", ipady=7, pady=(5, 15))

        tk.Button(
            right, text="ADMIN LOGIN",
            command=self.login,
            bg=BURGUNDY, fg=WHITE,
            font=("Arial", 11, "bold"),
            relief="flat", pady=10,
            cursor="hand2"
        ).pack(fill="x")

    def login(self):
        email = self.email.get().strip().lower()
        password = self.password.get()

        if not email or not password:
            messagebox.showerror(
                "Login Error", "Enter email and password."
            )
            return

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            email.encode("utf-8"),
            200000
        ).hex()

        connection = get_connection()

        try:
            admin = connection.execute(
                """
                SELECT user_id, full_name
                FROM users
                WHERE email = ?
                AND password_hash = ?
                AND role = 'admin'
                """,
                (email, password_hash)
            ).fetchone()
        finally:
            connection.close()

        if admin is None:
            messagebox.showerror(
                "Access Denied",
                "Invalid administrator credentials."
            )
            return

        self.root.withdraw()
        dashboard = tk.Toplevel(self.root)
        AdminDashboard(dashboard)

        def close_dashboard():
            dashboard.destroy()
            self.root.destroy()

        dashboard.protocol(
            "WM_DELETE_WINDOW", close_dashboard
        )


if __name__ == "__main__":
    window = tk.Tk()
    app = AdminLogin(window)
    window.mainloop()
