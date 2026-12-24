
import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

BURGUNDY = "#80152F"
CREAM = "#F9EFF0"
WHITE = "#FFFFFF"
DARK = "#351522"


class MenuManagement:
    def __init__(self, root):
        self.root = root
        self.root.title("Taste Avenue | Menu Management")
        self.root.geometry("1000x650")
        self.root.configure(bg=CREAM)
        self.selected_id = None
        self.build_interface()
        self.load_menu()

    def build_interface(self):
        tk.Label(
            self.root, text="TASTE AVENUE",
            font=("Georgia", 26, "bold"),
            bg=BURGUNDY, fg=WHITE, pady=20
        ).pack(fill="x")

        tk.Label(
            self.root, text="Menu Management",
            font=("Arial", 20, "bold"),
            bg=CREAM, fg=BURGUNDY
        ).pack(pady=15)

        form = tk.Frame(self.root, bg=WHITE, padx=20, pady=15)
        form.pack(fill="x", padx=25)

        tk.Label(form, text="Item Name", bg=WHITE, fg=DARK).grid(
            row=0, column=0, sticky="w"
        )
        tk.Label(form, text="Category", bg=WHITE, fg=DARK).grid(
            row=0, column=1, sticky="w"
        )
        tk.Label(form, text="Description", bg=WHITE, fg=DARK).grid(
            row=0, column=2, sticky="w"
        )
        tk.Label(form, text="Price (Rs.)", bg=WHITE, fg=DARK).grid(
            row=0, column=3, sticky="w"
        )

        self.name = tk.Entry(form, width=20)
        self.category = tk.Entry(form, width=16)
        self.description = tk.Entry(form, width=22)
        self.price = tk.Entry(form, width=12)

        self.name.grid(row=1, column=0, padx=5, pady=8)
        self.category.grid(row=1, column=1, padx=5)
        self.description.grid(row=1, column=2, padx=5)
        self.price.grid(row=1, column=3, padx=5)

        buttons = tk.Frame(self.root, bg=CREAM)
        buttons.pack(pady=15)

        self.make_button(buttons, "ADD ITEM", self.add_item).pack(
            side="left", padx=5
        )
        self.make_button(buttons, "UPDATE", self.update_item).pack(
            side="left", padx=5
        )
        self.make_button(buttons, "DELETE", self.delete_item).pack(
            side="left", padx=5
        )
        self.make_button(buttons, "CLEAR", self.clear_fields).pack(
            side="left", padx=5
        )

        table_frame = tk.Frame(self.root, bg=WHITE)
        table_frame.pack(fill="both", expand=True, padx=25, pady=10)

        columns = ("ID", "Name", "Category", "Description", "Price", "Available")

        self.table = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=12
        )

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=130, anchor="center")

        self.table.column("ID", width=50)
        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", self.select_item)

    def make_button(self, parent, text, command):
        return tk.Button(
            parent, text=text, command=command,
            bg=BURGUNDY, fg=WHITE,
            activebackground="#A12C4C",
            font=("Arial", 10, "bold"),
            relief="flat", padx=18, pady=10,
            cursor="hand2"
        )

    def load_menu(self):
        for row in self.table.get_children():
            self.table.delete(row)

        connection = get_connection()
        try:
            items = connection.execute(
                """
                SELECT item_id, item_name, category,
                       description, price, is_available
                FROM menu_items
                ORDER BY item_id
                """
            ).fetchall()

            for item in items:
                self.table.insert("", "end", values=(
                    item["item_id"],
                    item["item_name"],
                    item["category"],
                    item["description"] or "",
                    f'{item["price"]:.2f}',
                    "Yes" if item["is_available"] else "No"
                ))
        finally:
            connection.close()

    def get_form_data(self):
        name = self.name.get().strip()
        category = self.category.get().strip()
        description = self.description.get().strip()
        price_text = self.price.get().strip()

        if not name or not category or not price_text:
            messagebox.showerror(
                "Missing Information",
                "Enter item name, category and price."
            )
            return None

        try:
            price = float(price_text)
            if price <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Price", "Enter a valid price greater than zero."
            )
            return None

        return name, category, description, price

    def add_item(self):
        data = self.get_form_data()
        if data is None:
            return

        connection = get_connection()
        try:
            connection.execute(
                """
                INSERT INTO menu_items
                (item_name, category, description, price)
                VALUES (?, ?, ?, ?)
                """, data
            )
            connection.commit()
        finally:
            connection.close()

        self.load_menu()
        self.clear_fields()
        messagebox.showinfo("Success", "Menu item added successfully.")

    def select_item(self, event):
        selected = self.table.selection()
        if not selected:
            return

        values = self.table.item(selected[0], "values")
        self.selected_id = values[0]

        self.clear_entries_only()
        self.name.insert(0, values[1])
        self.category.insert(0, values[2])
        self.description.insert(0, values[3])
        self.price.insert(0, values[4])

    def update_item(self):
        if self.selected_id is None:
            messagebox.showwarning(
                "Select Item", "Select an item from the table first."
            )
            return

        data = self.get_form_data()
        if data is None:
            return

        connection = get_connection()
        try:
            connection.execute(
                """
                UPDATE menu_items
                SET item_name=?, category=?, description=?, price=?
                WHERE item_id=?
                """, (*data, self.selected_id)
            )
            connection.commit()
        finally:
            connection.close()

        self.load_menu()
        self.clear_fields()
        messagebox.showinfo("Success", "Menu item updated.")

    def delete_item(self):
        if self.selected_id is None:
            messagebox.showwarning(
                "Select Item", "Select an item from the table first."
            )
            return

        if not messagebox.askyesno(
            "Confirm Delete", "Delete this menu item?"
        ):
            return

        connection = get_connection()
        try:
            connection.execute(
                "DELETE FROM menu_items WHERE item_id=?",
                (self.selected_id,)
            )
            connection.commit()
        except Exception:
            messagebox.showerror(
                "Cannot Delete",
                "This item may already be used in an order."
            )
        finally:
            connection.close()

        self.load_menu()
        self.clear_fields()

    def clear_entries_only(self):
        for field in (self.name, self.category,
                      self.description, self.price):
            field.delete(0, tk.END)

    def clear_fields(self):
        self.clear_entries_only()
        self.selected_id = None
        for item in self.table.selection():
            self.table.selection_remove(item)


if __name__ == "__main__":
    window = tk.Tk()
    app = MenuManagement(window)
    window.mainloop()
