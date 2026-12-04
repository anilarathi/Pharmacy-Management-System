import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import date, timedelta
from database import create_database


def open_admin():

    create_database()

    root = tk.Toplevel()
    root.title("Admin Login")
    root.geometry("400x350")
    root.resizable(False, False)

    tk.Label(
        root,
        text="ADMIN LOGIN",
        font=("Arial", 20, "bold")
    ).pack(pady=25)

    tk.Label(root, text="Username").pack()
    username_entry = tk.Entry(root)
    username_entry.pack(pady=5)

    tk.Label(root, text="Password").pack()
    password_entry = tk.Entry(root, show="*")
    password_entry.pack(pady=5)

    def login():

        username = username_entry.get()
        password = password_entry.get()

        if username == "admin" and password == "1234":

            root.withdraw()
            open_dashboard()

        else:
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password."
            )

    tk.Button(
        root,
        text="Login",
        width=15,
        command=login
    ).pack(pady=20)

    def close_login():
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", close_login)

    # ADMIN DASHBOARD

    def open_dashboard():

        dashboard = tk.Toplevel(root)
        dashboard.title("Admin Dashboard")
        dashboard.geometry("850x650")

        dashboard.protocol("WM_DELETE_WINDOW", root.destroy)

        def get_connection():
            return sqlite3.connect("pharmacy.db")

        # ADD MEDICINE

        def add_medicine():

            form = tk.Toplevel(dashboard)
            form.title("Add Medicine")
            form.geometry("400x450")

            labels = [
                "Medicine ID",
                "Medicine Name",
                "Category",
                "Price",
                "Quantity",
                "Expiry Date (YYYY-MM-DD)"
            ]

            entries = {}

            for label in labels:

                tk.Label(form, text=label).pack(pady=5)

                entry = tk.Entry(form, width=35)
                entry.pack()

                entries[label] = entry

            def save_medicine():

                try:
                    medicine_id = entries["Medicine ID"].get().strip()
                    medicine_name = entries["Medicine Name"].get().strip()
                    category = entries["Category"].get().strip()
                    price = float(entries["Price"].get())
                    quantity = int(entries["Quantity"].get())
                    expiry_date = entries[
                        "Expiry Date (YYYY-MM-DD)"
                    ].get().strip()

                    date.fromisoformat(expiry_date)

                    if not medicine_id or not medicine_name or not category:
                        messagebox.showerror(
                            "Error",
                            "Please fill in all fields."
                        )
                        return

                    if price <= 0 or quantity < 0:
                        messagebox.showerror(
                            "Error",
                            "Enter a valid price and quantity."
                        )
                        return

                    connection = get_connection()
                    cursor = connection.cursor()

                    cursor.execute("""
                        INSERT INTO medicines
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        medicine_id,
                        medicine_name,
                        category,
                        price,
                        quantity,
                        expiry_date
                    ))

                    connection.commit()
                    connection.close()

                    messagebox.showinfo(
                        "Success",
                        "Medicine added successfully!"
                    )

                    form.destroy()

                except ValueError:
                    messagebox.showerror(
                        "Error",
                        "Enter valid numbers and a valid date."
                    )

                except sqlite3.IntegrityError:
                    messagebox.showerror(
                        "Error",
                        "Medicine ID already exists."
                    )

                except sqlite3.Error as error:
                    messagebox.showerror("Database Error", str(error))

            tk.Button(
                form,
                text="Save Medicine",
                command=save_medicine
            ).pack(pady=20)

        # VIEW MEDICINES

        def view_medicines():

            window = tk.Toplevel(dashboard)
            window.title("View Medicines")
            window.geometry("850x400")

            columns = (
                "ID", "Name", "Category",
                "Price", "Quantity", "Expiry"
            )

            tree = ttk.Treeview(
                window,
                columns=columns,
                show="headings"
            )

            for column in columns:
                tree.heading(column, text=column)
                tree.column(column, width=125)

            tree.pack(fill="both", expand=True)

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("SELECT * FROM medicines")
            records = cursor.fetchall()

            connection.close()

            for record in records:
                tree.insert("", "end", values=record)

        # SEARCH MEDICINE

        def search_medicine():

            window = tk.Toplevel(dashboard)
            window.title("Search Medicine")
            window.geometry("750x400")

            tk.Label(
                window,
                text="Enter Medicine ID or Name"
            ).pack(pady=10)

            search_entry = tk.Entry(window, width=40)
            search_entry.pack()

            columns = (
                "ID", "Name", "Category",
                "Price", "Quantity", "Expiry"
            )

            tree = ttk.Treeview(
                window,
                columns=columns,
                show="headings"
            )

            for column in columns:
                tree.heading(column, text=column)
                tree.column(column, width=115)

            tree.pack(fill="both", expand=True, pady=15)

            def search():

                for item in tree.get_children():
                    tree.delete(item)

                value = search_entry.get().strip()

                connection = get_connection()
                cursor = connection.cursor()

                cursor.execute("""
                    SELECT * FROM medicines
                    WHERE medicine_id LIKE ?
                    OR medicine_name LIKE ?
                """, (
                    "%" + value + "%",
                    "%" + value + "%"
                ))

                records = cursor.fetchall()
                connection.close()

                for record in records:
                    tree.insert("", "end", values=record)

                if not records:
                    messagebox.showinfo(
                        "Search",
                        "No medicine found."
                    )

            tk.Button(
                window,
                text="Search",
                command=search
            ).pack()

        # UPDATE MEDICINE

        def update_medicine():

            medicine_id = simpledialog.askstring(
                "Update Medicine",
                "Enter Medicine ID:"
            )

            if not medicine_id:
                return

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "SELECT * FROM medicines WHERE medicine_id=?",
                (medicine_id,)
            )

            record = cursor.fetchone()
            connection.close()

            if not record:
                messagebox.showerror(
                    "Error",
                    "Medicine not found."
                )
                return

            form = tk.Toplevel(dashboard)
            form.title("Update Medicine")
            form.geometry("400x450")

            labels = [
                "Medicine Name",
                "Category",
                "Price",
                "Quantity",
                "Expiry Date (YYYY-MM-DD)"
            ]

            values = [
                record[1],
                record[2],
                record[3],
                record[4],
                record[5]
            ]

            entries = {}

            for label, value in zip(labels, values):

                tk.Label(form, text=label).pack(pady=5)

                entry = tk.Entry(form, width=35)
                entry.insert(0, str(value))
                entry.pack()

                entries[label] = entry

            def save_changes():

                try:
                    name = entries["Medicine Name"].get().strip()
                    category = entries["Category"].get().strip()
                    price = float(entries["Price"].get())
                    quantity = int(entries["Quantity"].get())
                    expiry = entries[
                        "Expiry Date (YYYY-MM-DD)"
                    ].get().strip()

                    date.fromisoformat(expiry)

                    if not name or not category:
                        messagebox.showerror(
                            "Error",
                            "Please fill in all fields."
                        )
                        return

                    if price <= 0 or quantity < 0:
                        messagebox.showerror(
                            "Error",
                            "Enter a valid price and quantity."
                        )
                        return

                    connection = get_connection()
                    cursor = connection.cursor()

                    cursor.execute("""
                        UPDATE medicines
                        SET medicine_name=?,
                            category=?,
                            price=?,
                            quantity=?,
                            expiry_date=?
                        WHERE medicine_id=?
                    """, (
                        name,
                        category,
                        price,
                        quantity,
                        expiry,
                        medicine_id
                    ))

                    connection.commit()
                    connection.close()

                    messagebox.showinfo(
                        "Success",
                        "Medicine updated successfully!"
                    )

                    form.destroy()

                except ValueError:
                    messagebox.showerror(
                        "Error",
                        "Enter valid numbers and a valid date."
                    )

                except sqlite3.Error as error:
                    messagebox.showerror("Database Error", str(error))

            tk.Button(
                form,
                text="Save Changes",
                command=save_changes
            ).pack(pady=20)

        # DELETE MEDICINE

        def delete_medicine():

            medicine_id = simpledialog.askstring(
                "Delete Medicine",
                "Enter Medicine ID:"
            )

            if not medicine_id:
                return

            answer = messagebox.askyesno(
                "Confirm",
                "Are you sure you want to delete this medicine?"
            )

            if not answer:
                return

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM medicines WHERE medicine_id=?",
                (medicine_id,)
            )

            connection.commit()
            deleted = cursor.rowcount
            connection.close()

            if deleted:
                messagebox.showinfo(
                    "Success",
                    "Medicine deleted successfully!"
                )
            else:
                messagebox.showerror(
                    "Error",
                    "Medicine not found."
                )

        # MANAGE STOCK

        def manage_stock():

            medicine_id = simpledialog.askstring(
                "Manage Stock",
                "Enter Medicine ID:"
            )

            if not medicine_id:
                return

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT medicine_name, quantity
                FROM medicines
                WHERE medicine_id=?
            """, (medicine_id,))

            record = cursor.fetchone()
            connection.close()

            if not record:
                messagebox.showerror(
                    "Error",
                    "Medicine not found."
                )
                return

            name, current_stock = record

            choice = messagebox.askyesnocancel(
                "Manage Stock",
                f"Medicine: {name}\n"
                f"Current Stock: {current_stock}\n\n"
                "YES = Add Stock\n"
                "NO = Remove Stock\n"
                "CANCEL = Exit"
            )

            if choice is None:
                return

            amount = simpledialog.askinteger(
                "Stock Quantity",
                "Enter quantity:"
            )

            if amount is None:
                return

            if amount <= 0:
                messagebox.showerror(
                    "Error",
                    "Quantity must be greater than zero."
                )
                return

            connection = get_connection()
            cursor = connection.cursor()

            if choice:
                cursor.execute("""
                    UPDATE medicines
                    SET quantity = quantity + ?
                    WHERE medicine_id=?
                """, (amount, medicine_id))

            else:

                if amount > current_stock:
                    connection.close()
                    messagebox.showerror(
                        "Error",
                        "Not enough stock available."
                    )
                    return

                cursor.execute("""
                    UPDATE medicines
                    SET quantity = quantity - ?
                    WHERE medicine_id=?
                """, (amount, medicine_id))

            connection.commit()
            connection.close()

            messagebox.showinfo(
                "Success",
                "Stock updated successfully!"
            )

        # LOW STOCK ALERT

        def low_stock_alert():

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT medicine_id, medicine_name, quantity
                FROM medicines
                WHERE quantity <= 10
            """)

            records = cursor.fetchall()
            connection.close()

            if not records:
                messagebox.showinfo(
                    "Low Stock Alert",
                    "No medicines have low stock."
                )
                return

            message = "Medicines with low stock:\n\n"

            for record in records:
                message += (
                    f"{record[0]} - {record[1]} "
                    f"(Stock: {record[2]})\n"
                )

            messagebox.showwarning(
                "Low Stock Alert",
                message
            )

        # EXPIRY ALERT

        def expiry_alert():

            today = date.today()
            limit = today + timedelta(days=30)

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT medicine_id, medicine_name, expiry_date
                FROM medicines
            """)

            records = cursor.fetchall()
            connection.close()

            alerts = []

            for record in records:

                try:
                    expiry = date.fromisoformat(record[2])

                    if expiry <= limit:
                        alerts.append(record)

                except ValueError:
                    continue

            if not alerts:
                messagebox.showinfo(
                    "Expiry Alert",
                    "No medicines are expired or expiring "
                    "within 30 days."
                )
                return

            message = "Expired or soon-to-expire medicines:\n\n"

            for record in alerts:
                message += (
                    f"{record[0]} - {record[1]} "
                    f"(Expiry: {record[2]})\n"
                )

            messagebox.showwarning(
                "Expiry Alert",
                message
            )

        # VIEW CUSTOMER ORDERS

        def view_orders():

            window = tk.Toplevel(dashboard)
            window.title("Customer Orders")
            window.geometry("1000x500")

            columns = (
                "Order ID",
                "Customer",
                "Medicine ID",
                "Medicine",
                "Quantity",
                "Total",
                "Date",
                "Status"
            )

            tree = ttk.Treeview(
                window,
                columns=columns,
                show="headings"
            )

            for column in columns:
                tree.heading(column, text=column)
                tree.column(column, width=115)

            tree.pack(fill="both", expand=True, pady=10)

            def refresh_orders():

                for item in tree.get_children():
                    tree.delete(item)

                connection = get_connection()
                cursor = connection.cursor()

                cursor.execute("""
                    SELECT * FROM orders
                    ORDER BY order_id DESC
                """)

                records = cursor.fetchall()
                connection.close()

                for record in records:
                    tree.insert("", "end", values=record)

            def change_status(new_status):

                selected = tree.selection()

                if not selected:
                    messagebox.showwarning(
                        "Warning",
                        "Please select an order."
                    )
                    return

                values = tree.item(selected[0], "values")

                order_id = values[0]
                medicine_id = values[2]
                quantity = int(values[4])
                current_status = values[7]

                allowed = {
                    "Confirmed": ["Pending"],
                    "Completed": ["Confirmed"],
                    "Cancelled": ["Pending", "Confirmed"]
                }

                if current_status not in allowed[new_status]:
                    messagebox.showwarning(
                        "Warning",
                        f"This order cannot be marked as {new_status}."
                    )
                    return

                connection = get_connection()
                cursor = connection.cursor()

                if new_status == "Cancelled":

                    cursor.execute("""
                        UPDATE medicines
                        SET quantity = quantity + ?
                        WHERE medicine_id=?
                    """, (quantity, medicine_id))

                cursor.execute("""
                    UPDATE orders
                    SET status=?
                    WHERE order_id=?
                """, (new_status, order_id))

                connection.commit()
                connection.close()

                messagebox.showinfo(
                    "Success",
                    f"Order marked as {new_status}."
                )

                refresh_orders()

            button_frame = tk.Frame(window)
            button_frame.pack(pady=10)

            tk.Button(
                button_frame,
                text="Confirm Order",
                command=lambda: change_status("Confirmed")
            ).pack(side="left", padx=5)

            tk.Button(
                button_frame,
                text="Complete Order",
                command=lambda: change_status("Completed")
            ).pack(side="left", padx=5)

            tk.Button(
                button_frame,
                text="Cancel Order",
                command=lambda: change_status("Cancelled")
            ).pack(side="left", padx=5)

            tk.Button(
                button_frame,
                text="Refresh Orders",
                command=refresh_orders
            ).pack(side="left", padx=5)

            refresh_orders()

        # SALES REPORT

        def sales_report():

            window = tk.Toplevel(dashboard)
            window.title("Sales Report")
            window.geometry("850x450")

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT COUNT(*), COALESCE(SUM(total_price), 0)
                FROM orders
                WHERE status='Completed'
            """)

            result = cursor.fetchone()

            total_orders = result[0]
            total_sales = result[1]

            cursor.execute("""
                SELECT order_id, medicine_name, quantity,
                       total_price, order_date
                FROM orders
                WHERE status='Completed'
                ORDER BY order_id DESC
            """)

            records = cursor.fetchall()
            connection.close()

            tk.Label(
                window,
                text=f"Completed Orders: {total_orders}",
                font=("Arial", 14, "bold")
            ).pack(pady=5)

            tk.Label(
                window,
                text=f"Total Sales: {total_sales:.2f}",
                font=("Arial", 14, "bold")
            ).pack(pady=5)

            columns = (
                "Order ID",
                "Medicine",
                "Quantity",
                "Total Price",
                "Order Date"
            )

            tree = ttk.Treeview(
                window,
                columns=columns,
                show="headings"
            )

            for column in columns:
                tree.heading(column, text=column)
                tree.column(column, width=150)

            tree.pack(fill="both", expand=True, pady=10)

            for record in records:
                tree.insert("", "end", values=record)

        # DASHBOARD DESIGN

        tk.Label(
            dashboard,
            text="PHARMACY MANAGEMENT SYSTEM",
            font=("Arial", 20, "bold")
        ).pack(pady=20)

        tk.Label(
            dashboard,
            text="ADMIN DASHBOARD",
            font=("Arial", 15)
        ).pack(pady=5)

        button_frame = tk.Frame(dashboard)
        button_frame.pack(pady=20)

        buttons = [
            ("Add Medicine", add_medicine),
            ("View Medicines", view_medicines),
            ("Search Medicine", search_medicine),
            ("Update Medicine", update_medicine),
            ("Delete Medicine", delete_medicine),
            ("Manage Stock", manage_stock),
            ("Low Stock Alert", low_stock_alert),
            ("Expiry Alert", expiry_alert),
            ("View Customer Orders", view_orders),
            ("Sales Report", sales_report)
        ]

        for index, (text, command) in enumerate(buttons):

            row = index // 2
            column = index % 2

            tk.Button(
                button_frame,
                text=text,
                width=25,
                height=2,
                command=command
            ).grid(
                row=row,
                column=column,
                padx=15,
                pady=8
            )

        tk.Button(
            dashboard,
            text="Exit Admin",
            width=20,
            command=root.destroy
        ).pack(pady=20)


if __name__ == "__main__":

    main = tk.Tk()
    main.withdraw()

    open_admin()

    main.mainloop()