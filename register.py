
import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib
import re
from database import get_connection


BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"
DARK = "#351522"


class RegisterWindow:

    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue | Create Account")
        self.root.geometry("950x650")
        self.root.configure(bg=CREAM)
        self.root.resizable(False, False)

        self.build_interface()

    def build_interface(self):

        main = tk.Frame(self.root, bg=WHITE)
        main.place(relx=0.5, rely=0.5,
                   anchor="center", width=780, height=520)

        left = tk.Frame(main, bg=BURGUNDY, width=300)
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        tk.Label(
            left, text="TASTE\nAVENUE",
            font=("Georgia", 29, "bold"),
            bg=BURGUNDY, fg=WHITE
        ).pack(pady=(115, 15))

        tk.Label(
            left, text="Good Food.\nGreat Moments.",
            font=("Georgia", 15),
            bg=BURGUNDY, fg="#F5DCE3"
        ).pack()

        right = tk.Frame(main, bg=WHITE, padx=45, pady=25)
        right.pack(side="right", fill="both", expand=True)

        tk.Label(
            right, text="Create Account",
            font=("Arial", 25, "bold"),
            bg=WHITE, fg=BURGUNDY
        ).pack(anchor="w", pady=(15, 5))

        tk.Label(
            right, text="Join Taste Avenue today",
            font=("Arial", 10),
            bg=WHITE, fg="#777777"
        ).pack(anchor="w", pady=(0, 20))

        self.name = self.create_field(right, "Full Name")
        self.email = self.create_field(right, "Email Address")
        self.password = self.create_field(
            right, "Password", show="*"
        )
        self.confirm = self.create_field(
            right, "Confirm Password", show="*"
        )

        tk.Button(
            right, text="CREATE ACCOUNT",
            font=("Arial", 11, "bold"),
            bg=BURGUNDY, fg=WHITE,
            activebackground="#A12C4C",
            activeforeground=WHITE,
            relief="flat", cursor="hand2",
            height=2, command=self.register
        ).pack(fill="x", pady=(20, 10))

        tk.Label(
            right, text="Already have an account? Login",
            font=("Arial", 10),
            bg=WHITE, fg=BURGUNDY
        ).pack()

    def create_field(self, parent, label, show=""):

        tk.Label(
            parent, text=label,
            font=("Arial", 10, "bold"),
            bg=WHITE, fg=DARK
        ).pack(anchor="w", pady=(5, 3))

        entry = tk.Entry(
            parent, font=("Arial", 11),
            relief="solid", bd=1,
            show=show
        )
        entry.pack(fill="x", ipady=7)

        return entry

    def register(self):

        name = self.name.get().strip()
        email = self.email.get().strip().lower()
        password = self.password.get()
        confirm = self.confirm.get()

        if not all([name, email, password, confirm]):
            messagebox.showerror(
                "Registration Error", "All fields are required."
            )
            return

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            messagebox.showerror(
                "Invalid Email", "Enter a valid email address."
            )
            return

        if len(password) < 8:
            messagebox.showerror(
                "Weak Password", "Password must contain at least 8 characters."
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Password Error", "Passwords do not match."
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
            connection.execute("""
                INSERT INTO users
                (full_name, email, password_hash, role)
                VALUES (?, ?, ?, 'customer')
            """, (name, email, password_hash))

            connection.commit()

            messagebox.showinfo(
                "Success", "Your account has been created!"
            )

            self.root.destroy()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Registration Error",
                "This email is already registered."
            )

        finally:
            connection.close()


if __name__ == "__main__":
    window = tk.Tk()
    app = RegisterWindow(window)
    window.mainloop()
