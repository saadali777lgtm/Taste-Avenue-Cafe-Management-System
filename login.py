
import tkinter as tk
from tkinter import messagebox
import hashlib
from database import get_connection
from dashboard import CustomerDashboard

BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"
DARK = "#351522"


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue | Login")
        self.root.geometry("950x650")
        self.root.configure(bg=CREAM)
        self.root.resizable(False, False)
        self.build_interface()

    def build_interface(self):
        main = tk.Frame(self.root, bg=WHITE)
        main.place(relx=0.5, rely=0.5, anchor="center",
                   width=780, height=500)

        left = tk.Frame(main, bg=BURGUNDY, width=300)
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        tk.Label(
            left, text="TASTE\nAVENUE",
            font=("Georgia", 29, "bold"),
            bg=BURGUNDY, fg=WHITE
        ).pack(pady=(120, 15))

        tk.Label(
            left, text="Good Food.\nGreat Moments.",
            font=("Georgia", 15),
            bg=BURGUNDY, fg="#F5DCE3"
        ).pack()

        right = tk.Frame(main, bg=WHITE, padx=45, pady=35)
        right.pack(side="right", fill="both", expand=True)

        tk.Label(
            right, text="Welcome Back!",
            font=("Arial", 25, "bold"),
            bg=WHITE, fg=BURGUNDY
        ).pack(anchor="w", pady=(35, 8))

        tk.Label(
            right, text="Login to your customer account",
            font=("Arial", 10),
            bg=WHITE, fg="#777777"
        ).pack(anchor="w", pady=(0, 25))

        self.email = self.create_field(right, "Email Address")
        self.password = self.create_field(
            right, "Password", show="*"
        )

        tk.Button(
            right, text="LOGIN",
            font=("Arial", 11, "bold"),
            bg=BURGUNDY, fg=WHITE,
            relief="flat", height=2,
            cursor="hand2",
            command=self.login
        ).pack(fill="x", pady=(25, 10))

        tk.Label(
            right, text="Taste Avenue Customer Portal",
            font=("Arial", 9),
            bg=WHITE, fg="#777777"
        ).pack()

    def create_field(self, parent, label, show=""):
        tk.Label(
            parent, text=label,
            font=("Arial", 10, "bold"),
            bg=WHITE, fg=DARK
        ).pack(anchor="w", pady=(8, 3))

        entry = tk.Entry(
            parent, font=("Arial", 11),
            relief="solid", bd=1, show=show
        )
        entry.pack(fill="x", ipady=8)
        return entry

    def login(self):
        email = self.email.get().strip().lower()
        password = self.password.get()

        if not email or not password:
            messagebox.showerror(
                "Login Error", "Enter your email and password."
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
            user = connection.execute(
                """
                SELECT user_id, full_name, email, role
                FROM users
                WHERE email = ? AND password_hash = ?
                """,
                (email, password_hash)
            ).fetchone()
        finally:
            connection.close()

        if user is None:
            messagebox.showerror(
                "Login Failed", "Incorrect email or password."
            )
            return

        if user["role"] != "customer":
            messagebox.showerror(
                "Access Denied",
                "This login is for customer accounts only."
            )
            return

        self.open_dashboard(
            user["user_id"], user["full_name"]
        )

    def open_dashboard(self, customer_id, customer_name):
        dashboard = tk.Toplevel(self.root)

        CustomerDashboard(
            dashboard, customer_id, customer_name
        )

        self.root.withdraw()

        def close_dashboard():
            dashboard.destroy()
            self.root.destroy()

        dashboard.protocol("WM_DELETE_WINDOW", close_dashboard)


if __name__ == "__main__":
    window = tk.Tk()
    app = LoginWindow(window)
    window.mainloop()
