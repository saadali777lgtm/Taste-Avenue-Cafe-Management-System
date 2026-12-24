
import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"
DARK = "#351522"


class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue - Admin Dashboard")
        self.root.geometry("1000x650")
        self.root.configure(bg=CREAM)

        header = tk.Frame(root, bg=BURGUNDY, height=90)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="TASTE AVENUE",
            font=("Arial", 24, "bold"),
            bg=BURGUNDY, fg=WHITE
        ).pack(pady=(12, 0))

        tk.Label(
            header, text="ADMIN DASHBOARD",
            font=("Arial", 10, "bold"),
            bg=BURGUNDY, fg=WHITE
        ).pack()

        self.stats_frame = tk.Frame(root, bg=CREAM)
        self.stats_frame.pack(fill="x", padx=25, pady=25)

        self.stat_labels = {}

        self.create_stat("Customers", "customers")
        self.create_stat("Total Orders", "orders")
        self.create_stat("Completed Revenue", "revenue")
        self.create_stat("Pending Orders", "pending")

        buttons = tk.Frame(root, bg=CREAM)
        buttons.pack(pady=20)

        actions = [
            ("MENU MANAGEMENT", self.open_menu),
            ("CUSTOMERS", self.open_customers),
            ("ORDERS", self.open_orders),
            ("BILLING", self.open_billing),
            ("REPORTS", self.open_reports),
        ]

        for label, command in actions:
            tk.Button(
                buttons,
                text=label,
                command=command,
                bg=BURGUNDY,
                fg=WHITE,
                font=("Arial", 10, "bold"),
                width=18,
                pady=12,
                cursor="hand2"
            ).pack(pady=7)

        tk.Button(
            root,
            text="REFRESH DASHBOARD",
            command=self.refresh,
            bg=DARK,
            fg=WHITE,
            font=("Arial", 10, "bold"),
            padx=20,
            pady=10
        ).pack(pady=10)

        self.refresh()

    def create_stat(self, title, key):
        card = tk.Frame(
            self.stats_frame,
            bg=WHITE,
            highlightbackground=BURGUNDY,
            highlightthickness=1,
            padx=12,
            pady=15
        )
        card.pack(
            side="left",
            expand=True,
            fill="both",
            padx=6
        )

        tk.Label(
            card,
            text=title,
            bg=WHITE,
            fg=DARK,
            font=("Arial", 10, "bold")
        ).pack()

        value = tk.Label(
            card,
            text="0",
            bg=WHITE,
            fg=BURGUNDY,
            font=("Arial", 17, "bold")
        )
        value.pack(pady=8)

        self.stat_labels[key] = value

    def refresh(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM users WHERE role='customer'"
        )
        customers = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM orders"
        )
        orders = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(p.amount), 0)
            FROM payments p
            JOIN orders o ON p.order_id = o.order_id
            WHERE p.payment_status = 'Paid'
            AND o.status = 'Completed'
        """)
        revenue = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM orders
            WHERE status = 'Pending'
        """)
        pending = cursor.fetchone()[0]

        conn.close()

        self.stat_labels["customers"].config(
            text=str(customers)
        )
        self.stat_labels["orders"].config(
            text=str(orders)
        )
        self.stat_labels["revenue"].config(
            text=f"Rs. {revenue:,.2f}"
        )
        self.stat_labels["pending"].config(
            text=str(pending)
        )

    def open_window(self, module_name, class_name):
        try:
            module = __import__(module_name)
            window = tk.Toplevel(self.root)
            getattr(module, class_name)(window)

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error)
            )

    def open_menu(self):
        self.open_window(
            "menu",
            "MenuManagement"
        )

    def open_customers(self):
        self.open_window(
            "customers",
            "CustomerManagement"
        )

    def open_orders(self):
        self.open_window(
            "orders",
            "OrderManagement"
        )

    def open_billing(self):
        self.open_window(
            "billing",
            "BillingManagement"
        )

    def open_reports(self):
        ReportsWindow(tk.Toplevel(self.root))


class ReportsWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue - Revenue Reports")
        self.root.geometry("650x450")
        self.root.configure(bg=CREAM)

        tk.Label(
            root,
            text="REVENUE REPORTS",
            font=("Arial", 22, "bold"),
            bg=BURGUNDY,
            fg=WHITE,
            pady=18
        ).pack(fill="x")

        self.report_text = tk.Text(
            root,
            font=("Arial", 13),
            bg=WHITE,
            fg=DARK,
            height=12,
            width=55,
            padx=20,
            pady=20
        )
        self.report_text.pack(
            padx=25,
            pady=25,
            fill="both",
            expand=True
        )

        tk.Button(
            root,
            text="REFRESH REPORTS",
            command=self.load_reports,
            bg=BURGUNDY,
            fg=WHITE,
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(pady=10)

        self.load_reports()

    def load_reports(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COALESCE(SUM(
                    CASE
                        WHEN date(o.order_date, '+5 hours') =
                             date('now', '+5 hours')
                        THEN p.amount
                        ELSE 0
                    END
                ), 0),

                COALESCE(SUM(
                    CASE
                        WHEN strftime(
                            '%Y-%m',
                            o.order_date,
                            '+5 hours'
                        ) = strftime(
                            '%Y-%m',
                            'now',
                            '+5 hours'
                        )
                        THEN p.amount
                        ELSE 0
                    END
                ), 0),

                COUNT(DISTINCT o.order_id),
                COALESCE(SUM(p.amount), 0)

            FROM orders o
            JOIN payments p
                ON p.order_id = o.order_id

            WHERE p.payment_status = 'Paid'
            AND o.status = 'Completed'
        """)

        daily, monthly, completed, payments = cursor.fetchone()
        conn.close()

        self.report_text.config(state="normal")
        self.report_text.delete("1.0", "end")

        self.report_text.insert(
            "end",
            "TASTE AVENUE - BUSINESS REPORT\n"
            "====================================\n\n"
            f"Today's Revenue:       Rs. {daily:,.2f}\n\n"
            f"This Month's Revenue:  Rs. {monthly:,.2f}\n\n"
            f"Completed Orders:      {completed}\n\n"
            f"Payments Received:     Rs. {payments:,.2f}\n\n"
            "====================================\n"
            "Only paid and completed orders are included."
        )

        self.report_text.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = AdminDashboard(root)
    root.mainloop()
