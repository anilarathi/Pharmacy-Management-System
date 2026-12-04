import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

DB_NAME = "pharmacy.db"


def open_customer():

    root = tk.Toplevel()
    root.title("Customer Dashboard")
    root.geometry("900x600")
    root.resizable(False, False)

    cart = {}

    # DATABASE CONNECTION
    def connect_db():
        return sqlite3.connect(DB_NAME)

    # MAIN TITLE
    tk.Label(
        root,
        text="CUSTOMER DASHBOARD",
        font=("Arial", 22, "bold"),
        bg="#1976D2",
        fg="white",
        pady=15
    ).pack(fill="x")

    # MAIN FRAME
    main_frame = tk.Frame(root)
    main_frame.pack(fill="both", expand=True, padx=15, pady=15)

    # MEDICINE TABLE
    columns = ("ID", "Name", "Category", "Price", "Quantity")

    tree = ttk.Treeview(
        main_frame,
        columns=columns,
        show="headings",
        height=15
    )

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=150)

    tree.pack(fill="both", expand=True)

    # VIEW MEDICINES
    def view_medicines():

        for item in tree.get_children():
            tree.delete(item)

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM medicines")
            medicines = cursor.fetchall()

            for medicine in medicines:
                tree.insert("", "end", values=medicine)

            conn.close()

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    # SEARCH MEDICINES
    search_frame = tk.Frame(main_frame)
    search_frame.pack(fill="x", pady=10)

    tk.Label(
        search_frame,
        text="Search Medicine:",
        font=("Arial", 11)
    ).pack(side="left")

    search_entry = tk.Entry(search_frame, width=30)
    search_entry.pack(side="left", padx=10)

    def search_medicines():

        keyword = search_entry.get().strip()

        for item in tree.get_children():
            tree.delete(item)

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT * FROM medicines WHERE name LIKE ?",
                ('%' + keyword + '%',)
            )

            medicines = cursor.fetchall()

            for medicine in medicines:
                tree.insert("", "end", values=medicine)

            conn.close()

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    tk.Button(
        search_frame,
        text="Search",
        command=search_medicines,
        bg="#2196F3",
        fg="white"
    ).pack(side="left")

    # ADD TO CART
    def add_to_cart():

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a medicine."
            )
            return

        medicine = tree.item(selected[0])["values"]

        medicine_id = medicine[0]
        name = medicine[1]
        price = float(medicine[3])
        stock = int(medicine[4])

        if stock <= 0:
            messagebox.showwarning(
                "Out of Stock",
                "This medicine is unavailable."
            )
            return

        if medicine_id in cart:
            if cart[medicine_id]["quantity"] >= stock:
                messagebox.showwarning(
                    "Stock Limit",
                    "Available stock limit reached."
                )
                return

            cart[medicine_id]["quantity"] += 1

        else:
            cart[medicine_id] = {
                "name": name,
                "price": price,
                "quantity": 1
            }

        messagebox.showinfo(
            "Success",
            name + " added to cart!"
        )

    # VIEW CART
    def view_cart():

        cart_window = tk.Toplevel(root)
        cart_window.title("Shopping Cart")
        cart_window.geometry("650x450")

        tk.Label(
            cart_window,
            text="MY SHOPPING CART",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        cart_columns = (
            "ID",
            "Medicine",
            "Price",
            "Quantity",
            "Total"
        )

        cart_tree = ttk.Treeview(
            cart_window,
            columns=cart_columns,
            show="headings",
            height=12
        )

        for col in cart_columns:
            cart_tree.heading(col, text=col)
            cart_tree.column(col, width=110)

        cart_tree.pack(fill="both", expand=True, padx=10)

        total_label = tk.Label(
            cart_window,
            text="Total: ₹0.00",
            font=("Arial", 14, "bold")
        )
        total_label.pack(pady=10)

        def refresh_cart():

            for item in cart_tree.get_children():
                cart_tree.delete(item)

            grand_total = 0

            for medicine_id, details in cart.items():

                total = (
                    details["price"] *
                    details["quantity"]
                )

                grand_total += total

                cart_tree.insert(
                    "",
                    "end",
                    values=(
                        medicine_id,
                        details["name"],
                        details["price"],
                        details["quantity"],
                        total
                    )
                )

            total_label.config(
                text=f"Total: ₹{grand_total:.2f}"
            )

        # REMOVE FROM CART
        def remove_from_cart():

            selected = cart_tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Warning",
                    "Select an item to remove."
                )
                return

            medicine = cart_tree.item(selected[0])["values"]
            medicine_id = medicine[0]

            if medicine_id in cart:
                del cart[medicine_id]

            refresh_cart()

            messagebox.showinfo(
                "Success",
                "Medicine removed from cart."
            )

        tk.Button(
            cart_window,
            text="Remove from Cart",
            command=remove_from_cart,
            bg="#E53935",
            fg="white"
        ).pack(pady=5)

        # PLACE ORDER
        def place_order():

            if not cart:
                messagebox.showwarning(
                    "Empty Cart",
                    "Your cart is empty."
                )
                return

            total = sum(
                details["price"] * details["quantity"]
                for details in cart.values()
            )

            confirm = messagebox.askyesno(
                "Confirm Order",
                f"Place your order?\n\nTotal: ₹{total:.2f}"
            )

            if not confirm:
                return

            conn = None

            try:
                conn = connect_db()
                cursor = conn.cursor()

                for medicine_id, details in cart.items():

                    cursor.execute(
                        "SELECT quantity FROM medicines WHERE id = ?",
                        (medicine_id,)
                    )

                    result = cursor.fetchone()

                    if result is None:
                        raise ValueError(
                            f"{details['name']} is no longer available."
                        )

                    if result[0] < details["quantity"]:
                        raise ValueError(
                            f"Insufficient stock for {details['name']}."
                        )

                for medicine_id, details in cart.items():

                    cursor.execute(
                        """
                        UPDATE medicines
                        SET quantity = quantity - ?
                        WHERE id = ?
                        """,
                        (
                            details["quantity"],
                            medicine_id
                        )
                    )

                conn.commit()

                cart.clear()

                messagebox.showinfo(
                    "Order Successful",
                    f"Your order has been placed!\n\nTotal: ₹{total:.2f}"
                )

                cart_window.destroy()
                view_medicines()

            except (sqlite3.Error, ValueError) as e:

                if conn:
                    conn.rollback()

                messagebox.showerror(
                    "Order Error",
                    str(e)
                )

            finally:
                if conn:
                    conn.close()

        tk.Button(
            cart_window,
            text="Place Order",
            command=place_order,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold")
        ).pack(pady=5)

        refresh_cart()

    # DASHBOARD BUTTONS
    button_frame = tk.Frame(root)
    button_frame.pack(pady=15)

    tk.Button(
        button_frame,
        text="View Medicines",
        command=view_medicines,
        width=16,
        bg="#2196F3",
        fg="white"
    ).grid(row=0, column=0, padx=5)

    tk.Button(
        button_frame,
        text="Add to Cart",
        command=add_to_cart,
        width=16,
        bg="#FF9800",
        fg="white"
    ).grid(row=0, column=1, padx=5)

    tk.Button(
        button_frame,
        text="View Cart",
        command=view_cart,
        width=16,
        bg="#4CAF50",
        fg="white"
    ).grid(row=0, column=2, padx=5)

    tk.Button(
        button_frame,
        text="Exit",
        command=root.destroy,
        width=16,
        bg="#E53935",
        fg="white"
    ).grid(row=0, column=3, padx=5)

    view_medicines()
