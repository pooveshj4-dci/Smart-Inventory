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
        query = """
            SELECT
                product_id,
                product_name,
                sku,
                stock_quantity,
                minimum_stock
            FROM products
            WHERE stock_quantity <= minimum_stock
            ORDER BY stock_quantity ASC
        """

        cursor.execute(query)
        low_stock_products = cursor.fetchall()

        low_stock_count = len(low_stock_products)

        return render_template(
            "dashboard.html",
            low_stock_products=low_stock_products,
            low_stock_count=low_stock_count
        )

    except Exception as error:
        print("Dashboard Error:", error)
        return "Unable to load dashboard."

    finally:
        cursor.close()
        connection.close()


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
if __name__ == "__main__":
    app.run(debug=True)