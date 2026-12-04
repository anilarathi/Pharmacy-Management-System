from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from pathlib import Path
from datetime import date, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

from database import create_database


# FLASK APPLICATION
app = Flask(__name__)
app.secret_key = "pharmacy_secret_key"


# DATABASE LOCATION
DB_PATH = Path(__file__).resolve().parent / "pharmacy.db"


# DATABASE CONNECTION
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# CREATE DATABASE
create_database()


# ADMIN LOGIN CHECK
def admin_required():
    return session.get("admin")


# CUSTOMER LOGIN CHECK
def customer_required():
    return session.get("customer_name")


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# ADMIN LOGIN
@app.route("/admin", methods=["GET", "POST"])
def admin():

    error = None

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "1234":

            session["admin"] = True

            return redirect(url_for("admin_dashboard"))

        else:
            error = "Invalid username or password!"

    return render_template("admin.html", error=error)


# ADMIN DASHBOARD
@app.route("/admin/dashboard")
def admin_dashboard():

    if not admin_required():
        return redirect(url_for("admin"))

    return render_template("admin_dashboard.html")


# ADD MEDICINE
@app.route("/admin/add-medicine", methods=["GET", "POST"])
def add_medicine():

    if not admin_required():
        return redirect(url_for("admin"))

    message = ""

    if request.method == "POST":

        medicine_id = request.form.get("medicine_id", "").strip()
        medicine_name = request.form.get("medicine_name", "").strip()
        category = request.form.get("category", "").strip()
        price = request.form.get("price", "")
        quantity = request.form.get("quantity", "")
        expiry_date = request.form.get("expiry_date", "")

        connection = None

        try:

            if not all([
                medicine_id, medicine_name, category,
                price, quantity, expiry_date
            ]):
                raise ValueError

            price = float(price)
            quantity = int(quantity)

            if price < 0 or quantity < 0:
                raise ValueError

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO medicines
                (medicine_id, medicine_name, category,
                 price, quantity, expiry_date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                medicine_id, medicine_name, category,
                price, quantity, expiry_date
            ))

            connection.commit()
            message = "Medicine added successfully!"

        except sqlite3.IntegrityError:
            message = "Medicine ID already exists!"

        except (ValueError, sqlite3.Error):
            message = "Unable to add medicine. Check the entered details."

        finally:
            if connection:
                connection.close()

    return render_template("add_medicine.html", message=message)


# VIEW MEDICINES
@app.route("/admin/view-medicines")
def view_medicines():

    if not admin_required():
        return redirect(url_for("admin"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT medicine_id, medicine_name, category,
               price, quantity, expiry_date
        FROM medicines
        ORDER BY medicine_name
    """)

    medicines = cursor.fetchall()
    connection.close()

    return render_template(
        "view_medicines.html",
        medicines=medicines
    )


# SEARCH MEDICINE
@app.route("/admin/search-medicine", methods=["GET", "POST"])
def search_medicine():

    if not admin_required():
        return redirect(url_for("admin"))

    medicines = None

    if request.method == "POST":

        keyword = request.form.get("keyword", "").strip()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT medicine_id, medicine_name, category,
                   price, quantity, expiry_date
            FROM medicines
            WHERE medicine_name LIKE ?
            ORDER BY medicine_name
        """, ('%' + keyword + '%',))

        medicines = cursor.fetchall()
        connection.close()

    return render_template(
        "search_medicine.html",
        medicines=medicines
    )


# UPDATE MEDICINE
@app.route("/admin/update-medicine", methods=["GET", "POST"])
def update_medicine():

    if not admin_required():
        return redirect(url_for("admin"))

    message = ""

    if request.method == "POST":

        medicine_id = request.form.get("medicine_id", "").strip()
        connection = None

        try:

            if not medicine_id:
                raise ValueError

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT medicine_name, category, price,
                       quantity, expiry_date
                FROM medicines
                WHERE medicine_id = ?
            """, (medicine_id,))

            medicine = cursor.fetchone()

            if medicine is None:
                message = "Medicine ID not found!"

            else:

                medicine_name = (
                    request.form.get("medicine_name", "").strip()
                    or medicine[0]
                )

                category = (
                    request.form.get("category", "").strip()
                    or medicine[1]
                )

                price = float(
                    request.form.get("price") or medicine[2]
                )

                quantity = int(
                    request.form.get("quantity") or medicine[3]
                )

                expiry_date = (
                    request.form.get("expiry_date") or medicine[4]
                )

                if price < 0 or quantity < 0:
                    raise ValueError

                cursor.execute("""
                    UPDATE medicines
                    SET medicine_name = ?,
                        category = ?,
                        price = ?,
                        quantity = ?,
                        expiry_date = ?
                    WHERE medicine_id = ?
                """, (
                    medicine_name, category, price,
                    quantity, expiry_date, medicine_id
                ))

                connection.commit()
                message = "Medicine updated successfully!"

        except ValueError:
            message = "Enter valid medicine details!"

        except sqlite3.Error:
            message = "Database error. Unable to update medicine."

        finally:
            if connection:
                connection.close()

    return render_template(
        "update_medicine.html",
        message=message
    )


# DELETE MEDICINE
@app.route("/admin/delete-medicine", methods=["GET", "POST"])
def delete_medicine():

    if not admin_required():
        return redirect(url_for("admin"))

    message = ""

    if request.method == "POST":

        medicine_id = request.form.get("medicine_id", "").strip()
        connection = None

        try:

            if not medicine_id:
                raise ValueError

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM medicines WHERE medicine_id = ?",
                (medicine_id,)
            )

            if cursor.rowcount > 0:
                connection.commit()
                message = "Medicine deleted successfully!"
            else:
                message = "Medicine ID not found!"

        except (ValueError, sqlite3.Error):
            message = "Unable to delete medicine."

        finally:
            if connection:
                connection.close()

    return render_template(
        "delete_medicine.html",
        message=message
    )


# MANAGE STOCK
@app.route("/admin/manage-stock", methods=["GET", "POST"])
def manage_stock():

    if not admin_required():
        return redirect(url_for("admin"))

    message = ""

    if request.method == "POST":

        medicine_id = request.form.get("medicine_id", "").strip()
        quantity = request.form.get("quantity", "").strip()
        connection = None

        try:

            if not medicine_id or not quantity:
                raise ValueError

            quantity = int(quantity)

            if quantity < 0:
                raise ValueError

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE medicines
                SET quantity = ?
                WHERE medicine_id = ?
            """, (quantity, medicine_id))

            if cursor.rowcount > 0:
                connection.commit()
                message = "Stock updated successfully!"
            else:
                message = "Medicine ID not found!"

        except ValueError:
            message = "Enter a valid Medicine ID and quantity!"

        except sqlite3.Error:
            message = "Unable to update stock!"

        finally:
            if connection:
                connection.close()

    return render_template(
        "manage_stock.html",
        message=message
    )


# LOW STOCK ALERT
@app.route("/admin/low-stock")
def low_stock():

    if not admin_required():
        return redirect(url_for("admin"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT medicine_id, medicine_name, category,
               price, quantity, expiry_date
        FROM medicines
        WHERE quantity <= 10
        ORDER BY quantity ASC
    """)

    medicines = cursor.fetchall()
    connection.close()

    return render_template(
        "low_stock.html",
        medicines=medicines
    )


# EXPIRY ALERT
@app.route("/admin/expiry-alert")
def expiry_alert():

    if not admin_required():
        return redirect(url_for("admin"))

    today = date.today()
    next_month = today + timedelta(days=30)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT medicine_id, medicine_name, category,
               price, quantity, expiry_date
        FROM medicines
        WHERE expiry_date <= ?
        ORDER BY expiry_date ASC
    """, (next_month.isoformat(),))

    medicines = cursor.fetchall()
    connection.close()

    return render_template(
        "expiry_alert.html",
        medicines=medicines,
        today=today.isoformat()
    )


# VIEW CUSTOMER ORDERS
@app.route("/admin/customer-orders")
def customer_orders():

    if not admin_required():
        return redirect(url_for("admin"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT order_id, customer_name, medicine_id,
               medicine_name, quantity, total_price,
               order_date, status
        FROM orders
        ORDER BY order_id DESC
    """)

    orders = cursor.fetchall()
    connection.close()

    return render_template(
        "customer_orders.html",
        orders=orders
    )


# ADMIN UPDATE ORDER STATUS
@app.route("/admin/update-order-status", methods=["POST"])
def update_order_status():

    if not admin_required():
        return redirect(url_for("admin"))

    order_id = request.form.get("order_id", "").strip()
    new_status = request.form.get("status", "").strip()

    allowed_statuses = [
        "Confirmed",
        "Completed",
        "Cancelled"
    ]

    if not order_id.isdigit() or new_status not in allowed_statuses:
        flash("Invalid order details.")
        return redirect(url_for("customer_orders"))

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT medicine_id, quantity, status
            FROM orders
            WHERE order_id = ?
        """, (order_id,))

        order = cursor.fetchone()

        if order is None:

            flash("Order not found.")

        else:

            medicine_id, quantity, current_status = order

            if current_status in ["Cancelled", "Completed"]:

                flash("This order can no longer be changed.")

            elif new_status == "Confirmed" and current_status != "Pending":

                flash("Only pending orders can be confirmed.")

            elif new_status == "Completed" and current_status != "Confirmed":

                flash("Confirm the order before completing it.")

            else:

                if new_status == "Cancelled":

                    cursor.execute("""
                        UPDATE medicines
                        SET quantity = quantity + ?
                        WHERE medicine_id = ?
                    """, (quantity, medicine_id))

                cursor.execute("""
                    UPDATE orders
                    SET status = ?
                    WHERE order_id = ?
                """, (new_status, order_id))

                connection.commit()

                flash("Order status updated to " + new_status + "!")

    except sqlite3.Error:

        connection.rollback()
        flash("Unable to update order status.")

    finally:

        connection.close()

    return redirect(url_for("customer_orders"))


# SALES REPORT
@app.route("/admin/sales-report")
def sales_report():

    if not admin_required():
        return redirect(url_for("admin"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM orders
        WHERE status = 'Completed'
    """)

    total_orders = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(total_price), 0)
        FROM orders
        WHERE status = 'Completed'
    """)

    total_sales = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(quantity), 0)
        FROM orders
        WHERE status = 'Completed'
    """)

    total_medicines_sold = cursor.fetchone()[0]

    # DISPLAY ONLY COMPLETED ORDERS IN THE REPORT
    cursor.execute("""
        SELECT order_id, customer_name, medicine_name,
               quantity, total_price, order_date, status
        FROM orders
        WHERE status = 'Completed'
        ORDER BY order_id DESC
    """)

    orders = cursor.fetchall()
    connection.close()

    return render_template(
        "sales_report.html",
        total_orders=total_orders,
        total_sales=total_sales,
        total_medicines_sold=total_medicines_sold,
        orders=orders
    )


# CUSTOMER LOGIN
@app.route("/customer", methods=["GET", "POST"])
def customer():

    error = None

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            error = "Please enter your username and password."
        else:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT customer_id, customer_name, password_hash
                FROM customers
                WHERE username = ?
            """, (username,))

            account = cursor.fetchone()
            connection.close()

            if account and check_password_hash(account[2], password):
                session.clear()
                session["customer_id"] = account[0]
                session["customer_name"] = account[1]
                session["customer_username"] = username
                session["cart"] = {}

                return redirect(url_for("customer_dashboard"))

            error = "Invalid username or password."

    return render_template("customer.html", error=error)


# CUSTOMER REGISTRATION
@app.route("/customer/register", methods=["GET", "POST"])
def customer_register():

    error = None
    message = None

    if request.method == "POST":

        customer_name = request.form.get("customer_name", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not customer_name or not username or not password or not confirm_password:
            error = "Please complete all fields."
        elif len(password) < 8:
            error = "Password must contain at least 8 characters."
        elif password != confirm_password:
            error = "Passwords do not match."
        else:
            password_hash = generate_password_hash(password)
            connection = get_connection()

            try:
                cursor = connection.cursor()
                cursor.execute("""
                    INSERT INTO customers
                    (customer_name, username, password_hash)
                    VALUES (?, ?, ?)
                """, (customer_name, username, password_hash))

                connection.commit()
                message = "Registration successful! You can now log in."

            except sqlite3.IntegrityError:
                error = "That username is already taken. Choose another one."

            except sqlite3.Error:
                error = "Unable to register. Please try again."

            finally:
                connection.close()

    return render_template(
        "customer_register.html",
        error=error,
        message=message
    )


# CUSTOMER DASHBOARD
@app.route("/customer/dashboard")
def customer_dashboard():

    if not customer_required():
        return redirect(url_for("customer"))

    return render_template(
        "customer_dashboard.html",
        customer_name=session["customer_name"]
    )


# CUSTOMER VIEW MEDICINES
@app.route("/customer/medicines")
def customer_medicines():

    if not customer_required():
        return redirect(url_for("customer"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT medicine_id, medicine_name, category,
               price, quantity, expiry_date
        FROM medicines
        WHERE quantity > 0 AND expiry_date >= ?
        ORDER BY medicine_name
    """, (date.today().isoformat(),))

    medicines = cursor.fetchall()
    connection.close()

    return render_template(
        "customer_medicines.html",
        medicines=medicines
    )


# CUSTOMER SEARCH MEDICINES
@app.route("/customer/search", methods=["GET", "POST"])
def customer_search():

    if not customer_required():
        return redirect(url_for("customer"))

    medicines = None

    if request.method == "POST":

        keyword = request.form.get("keyword", "").strip()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT medicine_id, medicine_name, category,
                   price, quantity, expiry_date
            FROM medicines
            WHERE medicine_name LIKE ?
              AND quantity > 0
              AND expiry_date >= ?
            ORDER BY medicine_name
        """, ('%' + keyword + '%', date.today().isoformat()))

        medicines = cursor.fetchall()
        connection.close()

    return render_template(
        "customer_search.html",
        medicines=medicines
    )


# ADD MEDICINE TO CART
@app.route("/customer/add-to-cart", methods=["POST"])
def add_to_cart():

    if not customer_required():
        return redirect(url_for("customer"))

    medicine_id = request.form.get("medicine_id", "").strip()

    try:

        quantity = int(request.form.get("quantity", "1"))

        if quantity <= 0:
            raise ValueError

    except ValueError:

        flash("Please enter a valid quantity.")
        return redirect(url_for("customer_medicines"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT quantity, expiry_date
        FROM medicines
        WHERE medicine_id = ?
    """, (medicine_id,))

    medicine = cursor.fetchone()
    connection.close()

    if medicine is None:

        flash("Medicine not found.")
        return redirect(url_for("customer_medicines"))

    if medicine[1] < date.today().isoformat():

        flash("This medicine has expired.")
        return redirect(url_for("customer_medicines"))

    cart = session.get("cart", {})
    current_quantity = int(cart.get(medicine_id, 0))

    if current_quantity + quantity > medicine[0]:

        flash("Requested quantity is not available in stock.")
        return redirect(url_for("customer_medicines"))

    cart[medicine_id] = current_quantity + quantity
    session["cart"] = cart

    flash("Medicine added to cart successfully!")

    return redirect(url_for("customer_cart"))


# VIEW CART
@app.route("/customer/cart")
def customer_cart():

    if not customer_required():
        return redirect(url_for("customer"))

    cart = session.get("cart", {})
    cart_items = []
    grand_total = 0

    connection = get_connection()
    cursor = connection.cursor()

    for medicine_id, quantity in cart.items():

        cursor.execute("""
            SELECT medicine_id, medicine_name, price, quantity
            FROM medicines
            WHERE medicine_id = ?
        """, (medicine_id,))

        medicine = cursor.fetchone()

        if medicine:

            subtotal = medicine[2] * int(quantity)
            grand_total += subtotal

            cart_items.append({
                "medicine_id": medicine[0],
                "medicine_name": medicine[1],
                "price": medicine[2],
                "quantity": int(quantity),
                "available_quantity": medicine[3],
                "subtotal": subtotal
            })

    connection.close()

    return render_template(
        "customer_cart.html",
        cart_items=cart_items,
        grand_total=grand_total
    )


# REMOVE FROM CART
@app.route("/customer/remove-from-cart", methods=["POST"])
def remove_from_cart():

    if not customer_required():
        return redirect(url_for("customer"))

    medicine_id = request.form.get("medicine_id", "").strip()

    cart = session.get("cart", {})

    if medicine_id in cart:

        del cart[medicine_id]
        session["cart"] = cart

        flash("Medicine removed from cart.")

    return redirect(url_for("customer_cart"))


# PLACE ORDER
@app.route("/customer/place-order", methods=["POST"])
def place_order():

    if not customer_required():
        return redirect(url_for("customer"))

    cart = session.get("cart", {})

    if not cart:

        flash("Your cart is empty.")
        return redirect(url_for("customer_cart"))

    connection = get_connection()

    try:

        cursor = connection.cursor()
        order_date = date.today().isoformat()
        customer_name = session["customer_name"]

        # CHECK STOCK AND SAVE EACH CART ITEM
        for medicine_id, quantity in cart.items():

            quantity = int(quantity)

            cursor.execute("""
                SELECT medicine_name, price, quantity, expiry_date
                FROM medicines
                WHERE medicine_id = ?
            """, (medicine_id,))

            medicine = cursor.fetchone()

            if medicine is None:
                raise ValueError(
                    "A medicine in your cart is no longer available."
                )

            medicine_name, price, available_quantity, expiry_date = medicine

            if expiry_date < order_date:
                raise ValueError(medicine_name + " has expired.")

            if quantity <= 0 or quantity > available_quantity:
                raise ValueError(
                    "Insufficient stock for " + medicine_name + "."
                )

            total_price = price * quantity

            cursor.execute("""
                UPDATE medicines
                SET quantity = quantity - ?
                WHERE medicine_id = ? AND quantity >= ?
            """, (quantity, medicine_id, quantity))

            if cursor.rowcount != 1:
                raise ValueError(
                    "Stock changed. Please review your cart."
                )

            cursor.execute("""
                INSERT INTO orders
                (customer_name, medicine_id, medicine_name,
                 quantity, total_price, order_date, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                customer_name,
                medicine_id,
                medicine_name,
                quantity,
                total_price,
                order_date,
                "Pending"
            ))

        connection.commit()

        session["cart"] = {}

        flash("Your order has been placed successfully!")

        return redirect(url_for("customer_dashboard"))

    except (ValueError, sqlite3.Error) as error:

        connection.rollback()

        if isinstance(error, ValueError):
            flash(str(error))
        else:
            flash("Unable to place your order. Please try again.")

        return redirect(url_for("customer_cart"))

    finally:

        connection.close()


# CUSTOMER LOGOUT
@app.route("/customer/logout")
def customer_logout():

    session.pop("customer_id", None)
    session.pop("customer_name", None)
    session.pop("customer_username", None)
    session.pop("cart", None)

    return redirect(url_for("home"))


# ADMIN LOGOUT
@app.route("/admin/logout")
def admin_logout():

    session.pop("admin", None)

    return redirect(url_for("home"))


# RUN APPLICATION
if __name__ == "__main__":

    app.run(host="127.0.0.1", port=5000, debug=False)
