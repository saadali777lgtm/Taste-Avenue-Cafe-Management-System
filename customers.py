
import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"


class CustomerManagement:
    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue | Customer Management")
        self.root.geometry("950x600")
        self.root.configure(bg=CREAM)

        self.build_interface()
        self.load_customers()

    def build_interface(self):
        tk.Label(
            self.root,
            text="TASTE AVENUE",
            font=("Georgia", 26, "bold"),
            bg=BURGUNDY,
            fg=WHITE,
            pady=20
        ).pack(fill="x")

        tk.Label(
            self.root,
            text="Customer Management",
            font=("Arial", 21, "bold"),
            bg=CREAM,
            fg=BURGUNDY
        ).pack(pady=20)

        frame = tk.Frame(self.root, bg=WHITE, padx=15, pady=15)
        frame.pack(fill="both", expand=True, padx=25, pady=10)

        columns = ("ID", "Full Name", "Email", "Registration Date")

        self.table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=190, anchor="center")

        self.table.pack(fill="both", expand=True)

        tk.Button(
            self.root,
            text="REFRESH CUSTOMERS",
            command=self.load_customers,
            bg=BURGUNDY,
            fg=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(pady=15)

    def load_customers(self):
        for item in self.table.get_children():
            self.table.delete(item)

        connection = get_connection()

        try:
            customers = connection.execute(
                """
                SELECT user_id, full_name, email, created_at
                FROM users
                WHERE role = 'customer'
                ORDER BY user_id DESC
                """
            ).fetchall()

            for customer in customers:
                self.table.insert(
                    "",
                    "end",
                    values=(
                        customer["user_id"],
                        customer["full_name"],
                        customer["email"],
                        customer["created_at"]
                    )
                )
        finally:
            connection.close()


if __name__ == "__main__":
    window = tk.Tk()
    app = CustomerManagement(window)
    window.mainloop()
