
import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"

STATUSES = ["Pending", "Preparing", "Completed", "Cancelled"]


class OrderManagement:
    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue | Order Management")
        self.root.geometry("1050x650")
        self.root.configure(bg=CREAM)
        self.selected_order = None

        self.build_interface()
        self.load_orders()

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
            text="Order Management",
            font=("Arial", 21, "bold"),
            bg=CREAM,
            fg=BURGUNDY
        ).pack(pady=15)

        table_frame = tk.Frame(self.root, bg=WHITE, padx=15, pady=15)
        table_frame.pack(fill="both", expand=True, padx=25, pady=10)

        columns = (
            "Order ID",
            "Customer",
            "Email",
            "Total (Rs.)",
            "Status",
            "Order Date"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        widths = (80, 160, 190, 110, 110, 180)

        for col, width in zip(columns, widths):
            self.table.heading(col, text=col)
            self.table.column(col, width=width, anchor="center")

        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", self.select_order)

        controls = tk.Frame(self.root, bg=CREAM)
        controls.pack(pady=15)

        tk.Label(
            controls,
            text="Change Order Status:",
            font=("Arial", 11, "bold"),
            bg=CREAM,
            fg=BURGUNDY
        ).pack(side="left", padx=8)

        self.status = ttk.Combobox(
            controls,
            values=STATUSES,
            state="readonly",
            width=15
        )
        self.status.set("Pending")
        self.status.pack(side="left", padx=8)

        tk.Button(
            controls,
            text="UPDATE STATUS",
            command=self.update_status,
            bg=BURGUNDY,
            fg=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=9,
            cursor="hand2"
        ).pack(side="left", padx=8)

        tk.Button(
            controls,
            text="REFRESH",
            command=self.load_orders,
            bg=BURGUNDY,
            fg=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=9,
            cursor="hand2"
        ).pack(side="left", padx=8)

    def load_orders(self):
        for item in self.table.get_children():
            self.table.delete(item)

        connection = get_connection()

        try:
            orders = connection.execute(
                """
                SELECT
                    o.order_id,
                    u.full_name,
                    u.email,
                    o.total_amount,
                    o.status,
                    o.order_date
                FROM orders o
                JOIN users u ON o.customer_id = u.user_id
                ORDER BY o.order_id DESC
                """
            ).fetchall()

            for order in orders:
                self.table.insert(
                    "",
                    "end",
                    values=(
                        order["order_id"],
                        order["full_name"],
                        order["email"],
                        f'{order["total_amount"]:.2f}',
                        order["status"],
                        order["order_date"]
                    )
                )
        finally:
            connection.close()

    def select_order(self, event):
        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(selected[0], "values")
        self.selected_order = values[0]
        self.status.set(values[4])

    def update_status(self):
        if self.selected_order is None:
            messagebox.showwarning(
                "Select Order",
                "Please select an order first."
            )
            return

        new_status = self.status.get()

        connection = get_connection()

        try:
            connection.execute(
                """
                UPDATE orders
                SET status = ?
                WHERE order_id = ?
                """,
                (new_status, self.selected_order)
            )
            connection.commit()
        finally:
            connection.close()

        self.load_orders()
        self.selected_order = None

        messagebox.showinfo(
            "Success",
            "Order status updated successfully."
        )


if __name__ == "__main__":
    window = tk.Tk()
    app = OrderManagement(window)
    window.mainloop()
