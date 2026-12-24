
import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"
DARK = "#351522"


class BillingManagement:
    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue - Billing Management")
        self.root.geometry("900x550")
        self.root.configure(bg=CREAM)

        tk.Label(
            root,
            text="BILLING MANAGEMENT",
            font=("Arial", 22, "bold"),
            bg=BURGUNDY,
            fg=WHITE,
            pady=18
        ).pack(fill="x")

        frame = tk.Frame(root, bg=CREAM)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        columns = (
            "order_id", "customer", "total",
            "status", "payment"
        )

        self.table = ttk.Treeview(
            frame, columns=columns,
            show="headings", height=13
        )

        headings = {
            "order_id": "Order ID",
            "customer": "Customer",
            "total": "Total Amount",
            "status": "Order Status",
            "payment": "Payment Status"
        }

        for col, heading in headings.items():
            self.table.heading(col, text=heading)
            self.table.column(col, width=150, anchor="center")

        self.table.pack(fill="both", expand=True)

        controls = tk.Frame(root, bg=CREAM)
        controls.pack(pady=10)

        tk.Label(
            controls, text="Payment Method:",
            bg=CREAM, fg=DARK,
            font=("Arial", 11, "bold")
        ).pack(side="left", padx=5)

        self.method = ttk.Combobox(
            controls,
            values=("Cash", "Card", "Bank Transfer"),
            state="readonly",
            width=18
        )
        self.method.set("Cash")
        self.method.pack(side="left", padx=5)

        tk.Button(
            controls,
            text="PROCESS PAYMENT",
            command=self.process_payment,
            bg=BURGUNDY, fg=WHITE,
            font=("Arial", 10, "bold"),
            padx=15, pady=10
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="REFRESH",
            command=self.load_orders,
            bg=DARK, fg=WHITE,
            font=("Arial", 10, "bold"),
            padx=15, pady=10
        ).pack(side="left", padx=5)

        self.load_orders()

    def load_orders(self):
        for row in self.table.get_children():
            self.table.delete(row)

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                o.order_id,
                u.full_name,
                o.total_amount,
                o.status,
                COALESCE(
                    (SELECT p.payment_status
                     FROM payments p
                     WHERE p.order_id=o.order_id
                     ORDER BY p.payment_id DESC
                     LIMIT 1),
                    'Unpaid'
                )
            FROM orders o
            JOIN users u ON u.user_id=o.customer_id
            ORDER BY o.order_id DESC
        """)

        for row in cursor.fetchall():
            self.table.insert(
                "", "end",
                values=(
                    row[0], row[1],
                    f"Rs. {row[2]:,.2f}",
                    row[3], row[4]
                )
            )

        conn.close()

    def process_payment(self):
        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select an order first."
            )
            return

        order = self.table.item(selected[0], "values")
        order_id = int(order[0])
        order_status = order[3]
        payment_status = order[4]

        if order_status == "Cancelled":
            messagebox.showwarning(
                "Payment Error",
                "Cancelled orders cannot be paid."
            )
            return

        if payment_status == "Paid":
            messagebox.showwarning(
                "Already Paid",
                "This order has already been paid."
            )
            return

        method = self.method.get()

        if not method:
            messagebox.showwarning(
                "Payment Method",
                "Please select a payment method."
            )
            return

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO payments
                (order_id, amount, payment_method, payment_status)
                VALUES (?, ?, ?, 'Paid')
            """, (order_id, float(order[2].replace("Rs. ", "").replace(",", "")), method))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Payment processed successfully!"
            )

            self.load_orders()

        except Exception as error:
            conn.rollback()
            messagebox.showerror("Payment Error", str(error))

        finally:
            conn.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = BillingManagement(root)
    root.mainloop()
