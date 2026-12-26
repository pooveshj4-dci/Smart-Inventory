from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from database import get_db_connection

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from config import SECRET_KEY

app = Flask(__name__)
app.secret_key = SECRET_KEY


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        full_name = request.form["full_name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)
        connection = get_db_connection()

        if connection:
            cursor = connection.cursor()

            try:
                query = """
                    INSERT INTO users (full_name, email, password)
                    VALUES (%s, %s, %s)
                """
                cursor.execute(query, (full_name, email, hashed_password))
                connection.commit()
                flash("Registration successful!")

            except Exception as error:
                connection.rollback()
                flash("Registration failed. Email may already exist.")
                print("Registration Error:", error)

            finally:
                cursor.close()
                connection.close()

        else:
            flash("Database connection failed!")

        return redirect(url_for("register"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor(dictionary=True)

            try:
                query = "SELECT * FROM users WHERE email = %s"
                cursor.execute(query, (email,))
                user = cursor.fetchone()

                if user and check_password_hash(user["password"], password):
                    session["user_id"] = user["user_id"]
                    session["full_name"] = user["full_name"]
                    session["role"] = user["role"]

                    return redirect(url_for("dashboard"))

                flash("Invalid email or password!")

            except Exception as error:
                print("Login Error:", error)
                flash("Something went wrong!")

            finally:
                cursor.close()
                connection.close()

        else:
            flash("Database connection failed!")

    return render_template("login.html")




@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        # Total Products
        cursor.execute("""
            SELECT COUNT(*) AS total_products
            FROM products
        """)
        total_products = cursor.fetchone()["total_products"]

        # Total Categories
        cursor.execute("""
            SELECT COUNT(*) AS total_categories
            FROM categories
        """)
        total_categories = cursor.fetchone()["total_categories"]

        # Total Suppliers
        cursor.execute("""
            SELECT COUNT(*) AS total_suppliers
            FROM suppliers
        """)
        total_suppliers = cursor.fetchone()["total_suppliers"]

        # Total Customers
        cursor.execute("""
            SELECT COUNT(*) AS total_customers
            FROM customers
        """)
        total_customers = cursor.fetchone()["total_customers"]

        # Total Orders
        cursor.execute("""
            SELECT COUNT(*) AS total_orders
            FROM orders
        """)
        total_orders = cursor.fetchone()["total_orders"]

        # Low Stock Products
        cursor.execute("""
            SELECT
                product_id,
                product_name,
                sku,
                stock_quantity,
                minimum_stock
            FROM products
            WHERE stock_quantity > 0
            AND stock_quantity <= minimum_stock
            ORDER BY stock_quantity ASC
        """)

        low_stock_products = cursor.fetchall()
        low_stock_count = len(low_stock_products)

        # Out of Stock Products
        cursor.execute("""
            SELECT
                product_id,
                product_name,
                sku,
                stock_quantity,
                minimum_stock
            FROM products
            WHERE stock_quantity = 0
            ORDER BY product_name ASC
        """)

        out_of_stock_products = cursor.fetchall()
        out_of_stock_count = len(out_of_stock_products)

        return render_template(
            "dashboard.html",
            total_products=total_products,
            total_categories=total_categories,
            total_suppliers=total_suppliers,
            total_customers=total_customers,
            total_orders=total_orders,
            low_stock_products=low_stock_products,
            low_stock_count=low_stock_count,
            out_of_stock_products=out_of_stock_products,
            out_of_stock_count=out_of_stock_count
        )

    except Exception as error:
        print("Dashboard Error:", error)
        return "Unable to load dashboard."

    finally:
        cursor.close()
        connection.close()

@app.route("/orders", methods=["GET", "POST"])
def orders():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed!")
        return redirect(url_for("dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":

            customer_id = request.form["customer_id"]
            product_id = request.form["product_id"]
            quantity = int(request.form["quantity"])

            connection.start_transaction()

            cursor.execute(
                """SELECT selling_price, stock_quantity
                   FROM products
                   WHERE product_id = %s
                   FOR UPDATE""",
                (product_id,)
            )

            product = cursor.fetchone()

            if not product:
                raise Exception("Product not found!")

            if quantity <= 0 or quantity > product["stock_quantity"]:
                raise Exception("Insufficient stock!")

            subtotal = product["selling_price"] * quantity

            cursor.execute(
                """INSERT INTO orders
                   (customer_id, user_id, total_amount)
                   VALUES (%s, %s, %s)""",
                (customer_id, session["user_id"], subtotal)
            )

            order_id = cursor.lastrowid

            cursor.execute(
                """INSERT INTO order_items
                   (order_id, product_id, quantity, unit_price, subtotal)
                   VALUES (%s, %s, %s, %s, %s)""",
                (order_id, product_id, quantity,
                 product["selling_price"], subtotal)
            )

            cursor.execute(
                """UPDATE products
                   SET stock_quantity = stock_quantity - %s
                   WHERE product_id = %s""",
                (quantity, product_id)
            )

            connection.commit()
            flash("Order created successfully!")
            return redirect(url_for("orders"))

        # Load customers
        cursor.execute(
            "SELECT * FROM customers ORDER BY customer_name"
        )
        customers = cursor.fetchall()

        # Load products
        cursor.execute(
            "SELECT * FROM products ORDER BY product_name"
        )
        products = cursor.fetchall()

        # Load order history
        cursor.execute("""
            SELECT
                o.order_id,
                c.customer_name,
                o.order_date,
                o.total_amount,
                o.order_status
            FROM orders o
            LEFT JOIN customers c
                ON o.customer_id = c.customer_id
            ORDER BY o.order_id DESC
        """)

        order_history = cursor.fetchall()

        return render_template(
            "orders.html",
            customers=customers,
            products=products,
            order_history=order_history
        )

    except Exception as error:
        connection.rollback()
        print("Order Error:", error)
        flash(str(error))

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("orders"))

@app.route("/order/<int:order_id>")
def view_order(order_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed!")
        return redirect(url_for("orders"))

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                o.order_id,
                o.order_date,
                o.total_amount,
                o.order_status,
                c.customer_name
            FROM orders o
            LEFT JOIN customers c
                ON o.customer_id = c.customer_id
            WHERE o.order_id = %s
        """, (order_id,))

        order = cursor.fetchone()

        if not order:
            flash("Order not found!")
            return redirect(url_for("orders"))

        cursor.execute("""
            SELECT
                p.product_name,
                oi.quantity,
                oi.unit_price,
                oi.subtotal
            FROM order_items oi
            JOIN products p
                ON oi.product_id = p.product_id
            WHERE oi.order_id = %s
        """, (order_id,))

        items = cursor.fetchall()

        return render_template(
            "order_details.html",
            order=order,
            items=items
        )

    except Exception as error:
        print("Order Details Error:", error)
        flash("Unable to load order details!")
        return redirect(url_for("orders"))

    finally:
        cursor.close()
        connection.close()


@app.route("/update-order-status/<int:order_id>", methods=["POST"])
def update_order_status(order_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    new_status = request.form.get("order_status")

    if new_status not in ["pending", "completed", "cancelled"]:
        flash("Invalid order status!")
        return redirect(url_for("orders"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed!")
        return redirect(url_for("orders"))

    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        cursor.execute(
            "SELECT order_status FROM orders WHERE order_id = %s FOR UPDATE",
            (order_id,)
        )

        order = cursor.fetchone()

        if not order:
            raise Exception("Order not found!")

        old_status = order["order_status"]

        if old_status == "cancelled" and new_status != "cancelled":
            raise Exception("Cancelled orders cannot be reactivated!")

        if old_status != "cancelled" and new_status == "cancelled":

            cursor.execute("""
                SELECT product_id, quantity
                FROM order_items
                WHERE order_id = %s
            """, (order_id,))

            items = cursor.fetchall()

            for item in items:
                cursor.execute("""
                    UPDATE products
                    SET stock_quantity = stock_quantity + %s
                    WHERE product_id = %s
                """, (item["quantity"], item["product_id"]))

        cursor.execute("""
            UPDATE orders
            SET order_status = %s
            WHERE order_id = %s
        """, (new_status, order_id))

        connection.commit()
        flash("Order status updated successfully!")

    except Exception as error:
        connection.rollback()
        print("Status Update Error:", error)
        flash(str(error))

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("view_order", order_id=order_id))
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
@app.route("/products")
def products():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                SELECT
                    product_id,
                    product_name,
                    sku,
                    purchase_price,
                    selling_price,
                    stock_quantity,
                    minimum_stock
                FROM products
                ORDER BY product_id DESC
            """

            cursor.execute(query)
            product_list = cursor.fetchall()

            return render_template(
                "products.html",
                products=product_list
            )

        finally:
            cursor.close()
            connection.close()

    return "Database Connection Failed!"
@app.route("/add_product", methods=["GET", "POST"])
def add_product():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        product_name = request.form["product_name"]
        sku = request.form["sku"]
        purchase_price = request.form["purchase_price"]
        selling_price = request.form["selling_price"]
        stock_quantity = request.form["stock_quantity"]
        minimum_stock = request.form["minimum_stock"]

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor()

            try:
                query = """
                    INSERT INTO products
                    (product_name, sku, purchase_price,
                     selling_price, stock_quantity, minimum_stock)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """

                values = (
                    product_name,
                    sku,
                    purchase_price,
                    selling_price,
                    stock_quantity,
                    minimum_stock
                )

                cursor.execute(query, values)
                connection.commit()

                flash("Product added successfully!")
                return redirect(url_for("products"))

            except Exception as error:
                connection.rollback()
                print("Product Error:", error)
                flash("Failed to add product. Check the SKU.")

            finally:
                cursor.close()
                connection.close()

        else:
            flash("Database connection failed!")

    return render_template("add_product.html")
@app.route("/edit_product/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":

            product_name = request.form["product_name"]
            sku = request.form["sku"]
            purchase_price = request.form["purchase_price"]
            selling_price = request.form["selling_price"]
            stock_quantity = request.form["stock_quantity"]
            minimum_stock = request.form["minimum_stock"]

            query = """
                UPDATE products
                SET product_name=%s,
                    sku=%s,
                    purchase_price=%s,
                    selling_price=%s,
                    stock_quantity=%s,
                    minimum_stock=%s
                WHERE product_id=%s
            """

            values = (
                product_name, sku, purchase_price,
                selling_price, stock_quantity,
                minimum_stock, product_id
            )

            cursor.execute(query, values)
            connection.commit()

            return redirect(url_for("products"))

        cursor.execute(
            "SELECT * FROM products WHERE product_id=%s",
            (product_id,)
        )

        product = cursor.fetchone()

        if not product:
            return "Product not found!", 404

        return render_template(
            "edit_product.html",
            product=product
        )

    except Exception as error:
        connection.rollback()
        print("Edit Product Error:", error)
        return "Unable to update product."

    finally:
        cursor.close()
        connection.close()
@app.route("/delete_product/<int:product_id>", methods=["POST"])
def delete_product(product_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed!", "danger")
        return redirect(url_for("products"))

    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM products WHERE product_id = %s",
            (product_id,)
        )

        connection.commit()

        if cursor.rowcount > 0:
            flash("Product deleted successfully!", "success")
        else:
            flash("Product not found!", "danger")

    except Exception as error:
        connection.rollback()
        print("Delete Product Error:", error)
        flash(
            "Unable to delete product. It may be linked to an existing order.",
            "danger"
        )

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("products"))


@app.route("/restock_product/<int:product_id>", methods=["POST"])
def restock_product(product_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    quantity = request.form.get("quantity", type=int)

    if quantity is None or quantity <= 0:
        flash("Please enter a valid restock quantity!", "danger")
        return redirect(url_for("products"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed!", "danger")
        return redirect(url_for("products"))

    cursor = connection.cursor(dictionary=True)

    try:
        # Get current stock
        cursor.execute("""
            SELECT stock_quantity
            FROM products
            WHERE product_id = %s
            FOR UPDATE
        """, (product_id,))

        product = cursor.fetchone()

        if not product:
            flash("Product not found!", "danger")
            return redirect(url_for("products"))

        previous_stock = product["stock_quantity"]
        new_stock = previous_stock + quantity

        # Update product stock
        cursor.execute("""
            UPDATE products
            SET stock_quantity = %s
            WHERE product_id = %s
        """, (new_stock, product_id))

        # Insert stock movement history
        cursor.execute("""
            INSERT INTO stock_movements
            (product_id, previous_stock, quantity_added,
             new_stock, user_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            product_id,
            previous_stock,
            quantity,
            new_stock,
            session["user_id"]
        ))

        connection.commit()

        flash("Stock updated and history saved successfully!", "success")

    except Exception as error:
        connection.rollback()
        print("Restock Error:", error)
        flash("Unable to update stock!", "danger")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("products"))
@app.route("/stock_history")
def stock_history():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed!", "danger")
        return redirect(url_for("dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                sm.movement_id,
                p.product_name,
                p.sku,
                sm.previous_stock,
                sm.quantity_added,
                sm.new_stock,
                u.full_name,
                sm.movement_date
            FROM stock_movements sm
            JOIN products p
                ON sm.product_id = p.product_id
            JOIN users u
                ON sm.user_id = u.user_id
            ORDER BY sm.movement_date DESC
        """)

        movements = cursor.fetchall()

        return render_template(
            "stock_history.html",
            movements=movements
        )

    except Exception as error:
        print("Stock History Error:", error)
        flash("Unable to load stock history!", "danger")
        return redirect(url_for("dashboard"))

    finally:
        cursor.close()
        connection.close()
@app.route("/categories", methods=["GET", "POST"])
def categories():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":

            category_name = request.form["category_name"]
            description = request.form["description"]

            query = """
                INSERT INTO categories (category_name, description)
                VALUES (%s, %s)
            """

            cursor.execute(query, (category_name, description))
            connection.commit()

            flash("Category added successfully!", "success")
            return redirect(url_for("categories"))

        cursor.execute(
            "SELECT * FROM categories ORDER BY category_id DESC"
        )

        category_list = cursor.fetchall()

        return render_template(
            "categories.html",
            categories=category_list
        )

    except Exception as error:
        connection.rollback()
        print("Category Error:", error)
        flash("Unable to add category. Category may already exist.", "danger")
        return redirect(url_for("categories"))

    finally:
        cursor.close()
        connection.close()
@app.route("/edit_category/<int:category_id>", methods=["GET", "POST"])
def edit_category(category_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":

            category_name = request.form["category_name"]
            description = request.form["description"]

            query = """
                UPDATE categories
                SET category_name = %s,
                    description = %s
                WHERE category_id = %s
            """

            cursor.execute(
                query,
                (category_name, description, category_id)
            )

            connection.commit()

            flash("Category updated successfully!", "success")
            return redirect(url_for("categories"))

        cursor.execute(
            "SELECT * FROM categories WHERE category_id = %s",
            (category_id,)
        )

        category = cursor.fetchone()

        if not category:
            return "Category not found!", 404

        return render_template(
            "edit_category.html",
            category=category
        )

    except Exception as error:
        connection.rollback()
        print("Edit Category Error:", error)
        flash("Unable to update category.", "danger")
        return redirect(url_for("categories"))

    finally:
        cursor.close()
        connection.close()
@app.route("/delete_category/<int:category_id>", methods=["POST"])
def delete_category(category_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed!", "danger")
        return redirect(url_for("categories"))

    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM categories WHERE category_id = %s",
            (category_id,)
        )

        connection.commit()

        if cursor.rowcount > 0:
            flash("Category deleted successfully!", "success")
        else:
            flash("Category not found!", "danger")

    except Exception as error:
        connection.rollback()
        print("Delete Category Error:", error)
        flash(
            "Unable to delete category. It may be linked to existing products.",
            "danger"
        )

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("categories"))
@app.route("/suppliers", methods=["GET", "POST"])
def suppliers():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":

            supplier_name = request.form["supplier_name"]
            contact_person = request.form["contact_person"]
            email = request.form["email"]
            phone = request.form["phone"]
            address = request.form["address"]

            query = """
                INSERT INTO suppliers
                (supplier_name, contact_person, email, phone, address)
                VALUES (%s, %s, %s, %s, %s)
            """

            values = (
                supplier_name,
                contact_person,
                email,
                phone,
                address
            )

            cursor.execute(query, values)
            connection.commit()

            flash("Supplier added successfully!", "success")
            return redirect(url_for("suppliers"))

        cursor.execute(
            "SELECT * FROM suppliers ORDER BY supplier_id DESC"
        )

        supplier_list = cursor.fetchall()

        return render_template(
            "suppliers.html",
            suppliers=supplier_list
        )

    except Exception as error:
        connection.rollback()
        print("Supplier Error:", error)
        flash("Unable to add supplier. Please check the details.", "danger")
        return redirect(url_for("suppliers"))

    finally:
        cursor.close()
        connection.close()
@app.route("/edit_supplier/<int:supplier_id>", methods=["GET", "POST"])
def edit_supplier(supplier_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":

            supplier_name = request.form["supplier_name"]
            contact_person = request.form["contact_person"]
            email = request.form["email"]
            phone = request.form["phone"]
            address = request.form["address"]

            query = """
                UPDATE suppliers
                SET supplier_name=%s,
                    contact_person=%s,
                    email=%s,
                    phone=%s,
                    address=%s
                WHERE supplier_id=%s
            """

            values = (
                supplier_name,
                contact_person,
                email,
                phone,
                address,
                supplier_id
            )

            cursor.execute(query, values)
            connection.commit()

            flash("Supplier updated successfully!", "success")
            return redirect(url_for("suppliers"))

        cursor.execute(
            "SELECT * FROM suppliers WHERE supplier_id=%s",
            (supplier_id,)
        )

        supplier = cursor.fetchone()

        if not supplier:
            return "Supplier not found!"

        return render_template(
            "edit_supplier.html",
            supplier=supplier
        )

    except Exception as error:
        connection.rollback()
        print("Edit Supplier Error:", error)
        return "Unable to update supplier."

    finally:
        cursor.close()
        connection.close() 

@app.route("/delete_supplier/<int:supplier_id>", methods=["POST"])
def delete_supplier(supplier_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM suppliers WHERE supplier_id=%s",
            (supplier_id,)
        )

        connection.commit()

        flash("Supplier deleted successfully!", "success")

    except Exception as error:
        connection.rollback()
        print("Delete Supplier Error:", error)
        flash("Unable to delete supplier.", "danger")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("suppliers"))
 
@app.route("/customers", methods=["GET", "POST"])
def customers():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":

            customer_name = request.form["customer_name"]
            email = request.form["email"]
            phone = request.form["phone"]
            address = request.form["address"]

            query = """
                INSERT INTO customers
                (customer_name, email, phone, address)
                VALUES (%s, %s, %s, %s)
            """

            values = (
                customer_name,
                email,
                phone,
                address
            )

            cursor.execute(query, values)
            connection.commit()

            flash("Customer added successfully!", "success")

            return redirect(url_for("customers"))

        cursor.execute(
            "SELECT * FROM customers ORDER BY customer_id DESC"
        )

        customer_list = cursor.fetchall()

        return render_template(
            "customers.html",
            customers=customer_list
        )

    except Exception as error:
        connection.rollback()
        print("Customer Error:", error)
        flash("Unable to add customer.", "danger")
        return redirect(url_for("customers"))

    finally:
        cursor.close()
        connection.close()

@app.route("/edit_customer/<int:customer_id>", methods=["GET", "POST"])
def edit_customer(customer_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":

            customer_name = request.form["customer_name"]
            email = request.form["email"]
            phone = request.form["phone"]
            address = request.form["address"]

            query = """
                UPDATE customers
                SET customer_name=%s,
                    email=%s,
                    phone=%s,
                    address=%s
                WHERE customer_id=%s
            """

            values = (
                customer_name,
                email,
                phone,
                address,
                customer_id
            )

            cursor.execute(query, values)
            connection.commit()

            flash("Customer updated successfully!", "success")

            return redirect(url_for("customers"))

        cursor.execute(
            "SELECT * FROM customers WHERE customer_id=%s",
            (customer_id,)
        )

        customer = cursor.fetchone()

        if not customer:
            return "Customer not found!"

        return render_template(
            "edit_customer.html",
            customer=customer
        )

    except Exception as error:
        connection.rollback()
        print("Edit Customer Error:", error)
        return "Unable to update customer."

    finally:
        cursor.close()
        connection.close()

@app.route("/delete_customer/<int:customer_id>", methods=["POST"])
def delete_customer(customer_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM customers WHERE customer_id=%s",
            (customer_id,)
        )

        connection.commit()

        flash("Customer deleted successfully!", "success")

    except Exception as error:
        connection.rollback()
        print("Delete Customer Error:", error)
        flash("Unable to delete customer.", "danger")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("customers"))
@app.route("/reports")
def reports():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed!")
        return redirect(url_for("dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        # Sales Summary
        cursor.execute("""
            SELECT
                COUNT(*) AS total_orders,
                COALESCE(SUM(total_amount), 0) AS total_sales
            FROM orders
            WHERE order_status = 'completed'
        """)
        sales_data = cursor.fetchone()

        # Product Count
        cursor.execute("""
            SELECT COUNT(*) AS total_products
            FROM products
        """)
        product_data = cursor.fetchone()

        # Low Stock Count
        cursor.execute("""
            SELECT COUNT(*) AS low_stock_count
            FROM products
            WHERE stock_quantity <= minimum_stock
        """)
        low_stock_data = cursor.fetchone()

        # Order Status Summary
        cursor.execute("""
            SELECT
                order_status,
                COUNT(*) AS order_count
            FROM orders
            GROUP BY order_status
        """)
        status_data = cursor.fetchall()

        # Monthly Sales Analytics
        cursor.execute("""
            SELECT
                DATE_FORMAT(order_date, '%Y-%m') AS month,
                SUM(total_amount) AS monthly_sales
            FROM orders
            WHERE order_status = 'completed'
            GROUP BY DATE_FORMAT(order_date, '%Y-%m')
            ORDER BY month
        """)
        monthly_sales = cursor.fetchall()

        return render_template(
            "reports.html",
            sales_data=sales_data,
            product_data=product_data,
            low_stock_data=low_stock_data,
            status_data=status_data,
            monthly_sales=monthly_sales
        )

    except Exception as error:
        print("Reports Error:", error)
        flash("Unable to load reports!")
        return redirect(url_for("dashboard"))

    finally:
        cursor.close()
        connection.close()



if __name__ == "__main__":
    app.run(debug=True)