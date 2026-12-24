import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection
from order_history import OrderHistory

BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"
DARK = "#351522"


class CustomerDashboard:
    def __init__(self, root, customer_id, customer_name):
        self.root = root
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.cart = {}

        self.root.title("Taste Avenue | Customer Dashboard")
        self.root.geometry("1100x700")
        self.root.configure(bg=CREAM)

        self.build_interface()
        self.load_menu()
        self.update_cart()

    def build_interface(self):
        header = tk.Frame(self.root, bg=BURGUNDY, height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="TASTE AVENUE",
            font=("Georgia", 25, "bold"),
            bg=BURGUNDY, fg=WHITE
        ).pack(side="left", padx=30, pady=20)

        tk.Label(
            header, text=f"Welcome, {self.customer_name}",
            font=("Arial", 12, "bold"),
            bg=BURGUNDY, fg=WHITE
        ).pack(side="right", padx=30)

        content = tk.Frame(self.root, bg=CREAM)
        content.pack(fill="both", expand=True, padx=25, pady=20)

        menu_frame = tk.Frame(content, bg=WHITE, padx=15, pady=15)
        menu_frame.pack(side="left", fill="both", expand=True, padx=(0, 12))

        tk.Label(
            menu_frame, text="Our Menu",
            font=("Arial", 20, "bold"),
            bg=WHITE, fg=BURGUNDY
        ).pack(anchor="w", pady=(0, 12))

        columns = ("ID", "Item", "Category", "Price (Rs.)")

        self.menu_table = ttk.Treeview(
            menu_frame, columns=columns,
            show="headings", height=16
        )

        for col, width in zip(columns, (50, 180, 120, 100)):
            self.menu_table.heading(col, text=col)
            self.menu_table.column(col, width=width, anchor="center")

        self.menu_table.pack(fill="both", expand=True)

        tk.Label(
            menu_frame, text="Quantity:",
            font=("Arial", 10, "bold"),
            bg=WHITE, fg=DARK
        ).pack(anchor="w", pady=(12, 3))

        self.quantity = tk.Spinbox(
            menu_frame, from_=1, to=20, width=8,
            font=("Arial", 11)
        )
        self.quantity.pack(anchor="w")

        tk.Button(
            menu_frame, text="ADD TO CART",
            command=self.add_to_cart,
            bg=BURGUNDY, fg=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat", padx=18, pady=10,
            cursor="hand2"
        ).pack(anchor="w", pady=12)

        cart_frame = tk.Frame(content, bg=WHITE, width=340, padx=15, pady=15)
        cart_frame.pack(side="right", fill="y")
        cart_frame.pack_propagate(False)

        tk.Label(
            cart_frame, text="Your Cart",
            font=("Arial", 20, "bold"),
            bg=WHITE, fg=BURGUNDY
        ).pack(anchor="w", pady=(0, 12))

        self.cart_table = ttk.Treeview(
            cart_frame,
            columns=("Item", "Qty", "Subtotal"),
            show="headings",
            height=13
        )

        for col, width in zip(
            ("Item", "Qty", "Subtotal"), (130, 45, 105)
        ):
            self.cart_table.heading(col, text=col)
            self.cart_table.column(col, width=width, anchor="center")

        self.cart_table.pack(fill="both", expand=True)

        tk.Button(
            cart_frame, text="REMOVE SELECTED",
            command=self.remove_from_cart,
            bg="#A12C4C", fg=WHITE,
            relief="flat", pady=8
        ).pack(fill="x", pady=(12, 5))

        self.total_label = tk.Label(
            cart_frame, text="Total: Rs. 0.00",
            font=("Arial", 15, "bold"),
            bg=WHITE, fg=BURGUNDY
        )
        self.total_label.pack(anchor="w", pady=12)

        tk.Button(
            cart_frame, text="PLACE ORDER",
            command=self.place_order,
            bg=BURGUNDY, fg=WHITE,
            font=("Arial", 11, "bold"),
            relief="flat", pady=12,
            cursor="hand2"
        ).pack(fill="x")

        tk.Button(
            cart_frame,
            text="MY ORDER HISTORY",
            command=self.open_order_history,
            bg="#F1DDE2",
            fg=BURGUNDY,
            font=("Arial", 10, "bold"),
            relief="flat",
            pady=10,
            cursor="hand2"
        ).pack(fill="x", pady=(10, 0))

    def open_order_history(self):
        history_window = tk.Toplevel(self.root)
        OrderHistory(history_window, self.customer_id)

    def load_menu(self):
        for row in self.menu_table.get_children():
            self.menu_table.delete(row)

        connection = get_connection()
        try:
            items = connection.execute("""
                SELECT item_id, item_name, category, price
                FROM menu_items
                WHERE is_available = 1
                ORDER BY category, item_name
            """).fetchall()

            for item in items:
                self.menu_table.insert(
                    "", "end",
                    values=(
                        item["item_id"],
                        item["item_name"],
                        item["category"],
                        f'{item["price"]:.2f}'
                    )
                )
        finally:
            connection.close()

    def add_to_cart(self):
        selected = self.menu_table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Item", "Please select a food item first."
            )
            return

        try:
            quantity = int(self.quantity.get())
            if quantity < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Quantity", "Enter a valid quantity.")
            return

        values = self.menu_table.item(selected[0], "values")
        item_id = int(values[0])

        connection = get_connection()
        try:
            item = connection.execute("""
                SELECT item_id, item_name, price, is_available
                FROM menu_items WHERE item_id = ?
            """, (item_id,)).fetchone()
        finally:
            connection.close()

        if not item or not item["is_available"]:
            messagebox.showerror("Unavailable", "This item is unavailable.")
            self.load_menu()
            return

        if item_id in self.cart:
            self.cart[item_id]["quantity"] += quantity
        else:
            self.cart[item_id] = {
                "name": item["item_name"],
                "price": item["price"],
                "quantity": quantity
            }

        self.update_cart()

    def update_cart(self):
        for row in self.cart_table.get_children():
            self.cart_table.delete(row)

        total = 0

        for item_id, item in self.cart.items():
            subtotal = item["price"] * item["quantity"]
            total += subtotal

            self.cart_table.insert(
                "", "end", iid=str(item_id),
                values=(
                    item["name"],
                    item["quantity"],
                    f"{subtotal:.2f}"
                )
            )

        self.total_label.config(text=f"Total: Rs. {total:.2f}")

    def remove_from_cart(self):
        selected = self.cart_table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Item", "Select a cart item to remove."
            )
            return

        item_id = int(selected[0])
        self.cart.pop(item_id, None)
        self.update_cart()

    def place_order(self):
        if not self.cart:
            messagebox.showwarning(
                "Empty Cart", "Add items before placing an order."
            )
            return

        total = sum(
            item["price"] * item["quantity"]
            for item in self.cart.values()
        )

        if not messagebox.askyesno(
            "Confirm Order",
            f"Place your order for Rs. {total:.2f}?"
        ):
            return

        connection = get_connection()

        try:
            connection.execute("BEGIN")

            for item_id in self.cart:
                available = connection.execute("""
                    SELECT is_available, price
                    FROM menu_items WHERE item_id = ?
                """, (item_id,)).fetchone()

                if not available or not available["is_available"]:
                    raise ValueError(
                        "An item in your cart is no longer available."
                    )

            cursor = connection.execute("""
                INSERT INTO orders (customer_id, total_amount, status)
                VALUES (?, ?, 'Pending')
            """, (self.customer_id, total))

            order_id = cursor.lastrowid

            for item_id, item in self.cart.items():
                connection.execute("""
                    INSERT INTO order_items
                    (order_id, item_id, quantity, unit_price)
                    VALUES (?, ?, ?, ?)
                """, (
                    order_id,
                    item_id,
                    item["quantity"],
                    item["price"]
                ))

            connection.commit()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Order Error", str(error))
            return

        finally:
            connection.close()

        self.cart.clear()
        self.update_cart()

        messagebox.showinfo(
            "Order Placed",
            f"Your order #{order_id} has been placed successfully!\n"
            "Status: Pending"
        )


if __name__ == "__main__":
    window = tk.Tk()
    messagebox.showinfo(
        "Customer Login Required",
        "Please open this dashboard through the login system."
    )
    window.destroy()