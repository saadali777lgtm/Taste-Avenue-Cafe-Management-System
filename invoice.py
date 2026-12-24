import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection


BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"


class Invoice:
    def __init__(self, root, customer_id, order_id):
        self.root = root
        self.customer_id = customer_id
        self.order_id = order_id

        self.root.title("Taste Avenue | Order Invoice")
        self.root.geometry("750x600")
        self.root.configure(bg=CREAM)

        self.load_invoice()

    def load_invoice(self):
        connection = get_connection()

        try:
            order = connection.execute("""
                SELECT order_id, order_date, total_amount, status
                FROM orders
                WHERE order_id = ? AND customer_id = ?
            """, (self.order_id, self.customer_id)).fetchone()

            if not order:
                messagebox.showerror(
                    "Invoice Error", "Order not found."
                )
                self.root.destroy()
                return

            items = connection.execute("""
                SELECT menu_items.item_name,
                       order_items.quantity,
                       order_items.unit_price
                FROM order_items
                JOIN menu_items
                ON order_items.item_id = menu_items.item_id
                WHERE order_items.order_id = ?
            """, (self.order_id,)).fetchall()

        finally:
            connection.close()

        header = tk.Frame(self.root, bg=BURGUNDY, height=85)
        header.pack(fill="x")

        tk.Label(
            header,
            text="TASTE AVENUE",
            font=("Georgia", 25, "bold"),
            bg=BURGUNDY,
            fg=WHITE
        ).pack(pady=20)

        tk.Label(
            self.root,
            text="CUSTOMER INVOICE",
            font=("Arial", 22, "bold"),
            bg=CREAM,
            fg=BURGUNDY
        ).pack(pady=20)

        details = tk.Frame(self.root, bg=WHITE, padx=20, pady=15)
        details.pack(fill="x", padx=25)

        tk.Label(
            details,
            text=f"Order ID: #{order['order_id']}",
            font=("Arial", 12, "bold"),
            bg=WHITE
        ).pack(anchor="w", pady=4)

        tk.Label(
            details,
            text=f"Order Date: {order['order_date']}",
            font=("Arial", 11),
            bg=WHITE
        ).pack(anchor="w", pady=4)

        tk.Label(
            details,
            text=f"Order Status: {order['status']}",
            font=("Arial", 11, "bold"),
            fg=BURGUNDY,
            bg=WHITE
        ).pack(anchor="w", pady=4)

        columns = ("Food Item", "Quantity", "Unit Price", "Subtotal")

        table = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=10
        )

        for col in columns:
            table.heading(col, text=col)
            table.column(col, width=160, anchor="center")

        table.pack(fill="both", expand=True, padx=25, pady=20)

        for item in items:
            quantity = item["quantity"]
            price = item["unit_price"]

            table.insert(
                "",
                "end",
                values=(
                    item["item_name"],
                    quantity,
                    f"Rs. {price:.2f}",
                    f"Rs. {quantity * price:.2f}"
                )
            )

        tk.Label(
            self.root,
            text=f"TOTAL BILL: Rs. {order['total_amount']:.2f}",
            font=("Arial", 18, "bold"),
            bg=CREAM,
            fg=BURGUNDY
        ).pack(pady=15)


if __name__ == "__main__":
    root = tk.Tk()
    Invoice(root, customer_id=1, order_id=1)
    root.mainloop()