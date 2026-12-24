import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection
from invoice import Invoice


BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"


class OrderHistory:
    def __init__(self, root, customer_id):
        self.root = root
        self.customer_id = customer_id

        self.root.title("Taste Avenue | My Order History")
        self.root.geometry("950x600")
        self.root.configure(bg=CREAM)

        tk.Label(
            root,
            text="MY ORDER HISTORY",
            font=("Arial", 24, "bold"),
            bg=CREAM,
            fg=BURGUNDY
        ).pack(pady=25)

        columns = ("Order ID", "Date", "Total", "Status")

        self.table = ttk.Treeview(
            root,
            columns=columns,
            show="headings",
            height=14
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=200, anchor="center")

        self.table.pack(fill="both", expand=True, padx=25, pady=15)

        tk.Button(
            root,
            text="VIEW INVOICE",
            command=self.open_invoice,
            bg=BURGUNDY,
            fg=WHITE,
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=20,
            pady=10
        ).pack(pady=5)

        tk.Button(
            root,
            text="REFRESH ORDERS",
            command=self.load_orders,
            bg="#A12C4C",
            fg=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=20,
            pady=8
        ).pack(pady=5)

        self.load_orders()

    def load_orders(self):
        for row in self.table.get_children():
            self.table.delete(row)

        connection = get_connection()

        try:
            orders = connection.execute("""
                SELECT order_id, order_date, total_amount, status
                FROM orders
                WHERE customer_id = ?
                ORDER BY order_id DESC
            """, (self.customer_id,)).fetchall()

            for order in orders:
                self.table.insert(
                    "",
                    "end",
                    iid=str(order["order_id"]),
                    values=(
                        order["order_id"],
                        order["order_date"],
                        f'Rs. {order["total_amount"]:.2f}',
                        order["status"]
                    )
                )
        finally:
            connection.close()

    def open_invoice(self):
        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Order",
                "Please select an order first."
            )
            return

        order_id = int(selected[0])

        invoice_window = tk.Toplevel(self.root)

        Invoice(
            invoice_window,
            self.customer_id,
            order_id
        )


if __name__ == "__main__":
    root = tk.Tk()
    OrderHistory(root, customer_id=1)
    root.mainloop()