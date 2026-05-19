from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
import bcrypt

app = Flask(__name__)

# ================= APP CONFIG =================

app.secret_key = "supersecretkey"

app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "krishkunt#24"
app.config["MYSQL_DB"] = "estadio_store"

mysql = MySQL(app)


# ================= HOME PAGE =================

@app.route("/")
def home():

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM products")

    products = cursor.fetchall()

    cursor.close()

    return render_template(
        "index.html",
        products=products
    )


# ================= PRODUCTS PAGE =================

@app.route("/products")
def products_page():

    return render_template("products.html")


# ================= ADMIN DASHBOARD =================

@app.route("/admin")
def admin():

    if "user" not in session:
        return redirect("/login")

    if session["user"] != "admin":
        return "Access Denied"

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM products")

    products = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin.html",
        products=products
    )


# ================= ADD PRODUCT =================

@app.route("/add_product", methods=["GET", "POST"])
def add_product():

    if "user" not in session:
        return redirect("/login")

    if session["user"] != "admin":
        return "Access Denied"

    if request.method == "POST":

        name = request.form["name"]
        price = request.form["price"]
        image = request.form["image"]

        cursor = mysql.connection.cursor()

        query = """
        INSERT INTO products
        (
            name,
            price,
            image
        )

        VALUES(%s, %s, %s)
        """

        values = (
            name,
            price,
            image
        )

        cursor.execute(query, values)

        mysql.connection.commit()

        cursor.close()

        return redirect("/admin")

    return render_template("add_product.html")


# ================= DELETE PRODUCT =================

@app.route("/delete_product/<int:product_id>")
def delete_product(product_id):

    if "user" not in session:
        return redirect("/login")

    if session["user"] != "admin":
        return "Access Denied"

    cursor = mysql.connection.cursor()

    query = """
    DELETE FROM products
    WHERE id = %s
    """

    cursor.execute(query, (product_id,))

    mysql.connection.commit()

    cursor.close()

    return redirect("/admin")


# ================= CART PAGE =================

@app.route("/cart")
def cart():

    if "user" not in session:
        return redirect("/login")

    cursor = mysql.connection.cursor()

    query = """
    SELECT * FROM cart
    WHERE username = %s
    """

    cursor.execute(query, (session["user"],))

    cart_items = cursor.fetchall()

    cursor.close()

    return render_template(
        "cart.html",
        cart_items=cart_items
    )


# ================= ADD TO CART =================

@app.route("/add_to_cart/<int:product_id>")
def add_to_cart(product_id):

    if "user" not in session:
        return redirect("/login")

    cursor = mysql.connection.cursor()

    # CHECK EXISTING PRODUCT

    check_query = """
    SELECT * FROM cart
    WHERE username = %s
    AND product_name = (
        SELECT name FROM products
        WHERE id = %s
    )
    """

    cursor.execute(
        check_query,
        (session["user"], product_id)
    )

    existing_item = cursor.fetchone()

    # PRODUCT EXISTS

    if existing_item:

        update_query = """
        UPDATE cart
        SET quantity = quantity + 1
        WHERE id = %s
        """

        cursor.execute(
            update_query,
            (existing_item[0],)
        )

    else:

        product_query = """
        SELECT * FROM products
        WHERE id = %s
        """

        cursor.execute(
            product_query,
            (product_id,)
        )

        product = cursor.fetchone()

        insert_query = """
        INSERT INTO cart
        (
            username,
            product_name,
            price,
            image,
            quantity
        )

        VALUES(%s, %s, %s, %s, %s)
        """

        values = (
            session["user"],
            product[1],
            product[2],
            product[3],
            1
        )

        cursor.execute(insert_query, values)

    mysql.connection.commit()

    cursor.close()

    return redirect("/cart")


# ================= REMOVE FROM CART =================

@app.route("/remove_from_cart/<int:cart_id>")
def remove_from_cart(cart_id):

    if "user" not in session:
        return redirect("/login")

    cursor = mysql.connection.cursor()

    query = """
    DELETE FROM cart
    WHERE id = %s
    """

    cursor.execute(query, (cart_id,))

    mysql.connection.commit()

    cursor.close()

    return redirect("/cart")


# ================= INCREASE QUANTITY =================

@app.route("/increase_quantity/<int:cart_id>")
def increase_quantity(cart_id):

    cursor = mysql.connection.cursor()

    query = """
    UPDATE cart
    SET quantity = quantity + 1
    WHERE id = %s
    """

    cursor.execute(query, (cart_id,))

    mysql.connection.commit()

    cursor.close()

    return redirect("/cart")


# ================= DECREASE QUANTITY =================

@app.route("/decrease_quantity/<int:cart_id>")
def decrease_quantity(cart_id):

    cursor = mysql.connection.cursor()

    query = """
    SELECT quantity FROM cart
    WHERE id = %s
    """

    cursor.execute(query, (cart_id,))

    quantity = cursor.fetchone()[0]

    # REMOVE PRODUCT IF QUANTITY <= 1

    if quantity <= 1:

        delete_query = """
        DELETE FROM cart
        WHERE id = %s
        """

        cursor.execute(delete_query, (cart_id,))

    else:

        update_query = """
        UPDATE cart
        SET quantity = quantity - 1
        WHERE id = %s
        """

        cursor.execute(update_query, (cart_id,))

    mysql.connection.commit()

    cursor.close()

    return redirect("/cart")


# ================= CHECKOUT =================

@app.route("/checkout", methods=["GET", "POST"])
def checkout():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        address = request.form["address"]
        phone = request.form["phone"]

        cursor = mysql.connection.cursor()

        # GET CART ITEMS

        cart_query = """
        SELECT * FROM cart
        WHERE username = %s
        """

        cursor.execute(
            cart_query,
            (session["user"],)
        )

        cart_items = cursor.fetchall()

        # INSERT ORDERS

        for item in cart_items:

            total_price = item[3] * item[5]

            order_query = """
            INSERT INTO orders
            (
                username,
                product_name,
                quantity,
                total_price,
                address,
                phone
            )

            VALUES(%s, %s, %s, %s, %s, %s)
            """

            values = (
                session["user"],
                item[2],
                item[5],
                total_price,
                address,
                phone
            )

            cursor.execute(order_query, values)

        # CLEAR CART

        delete_query = """
        DELETE FROM cart
        WHERE username = %s
        """

        cursor.execute(
            delete_query,
            (session["user"],)
        )

        mysql.connection.commit()

        cursor.close()

        return render_template("success.html")

    return render_template("checkout.html")


# ================= LOGIN =================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cursor = mysql.connection.cursor()

        query = """
        SELECT * FROM users
        WHERE email = %s
        """

        cursor.execute(query, (email,))

        user = cursor.fetchone()

        cursor.close()

        if user:

            stored_password = user[3]

            if bcrypt.checkpw(
                password.encode("utf-8"),
                stored_password.encode("utf-8")
            ):

                session["user"] = user[1]

                return redirect("/")

        return "Invalid Email or Password"

    return render_template("login.html")


# ================= LOGOUT =================

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/")


# ================= REGISTER =================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]

        email = request.form["email"]

        password = request.form["password"]

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        cursor = mysql.connection.cursor()

        query = """
        INSERT INTO users
        (
            username,
            email,
            password
        )

        VALUES(%s, %s, %s)
        """

        values = (
            username,
            email,
            hashed_password
        )

        cursor.execute(query, values)

        mysql.connection.commit()

        cursor.close()

        return redirect("/login")

    return render_template("register.html")


# ================= RUN APP =================

if __name__ == "__main__":

    app.run(debug=True)