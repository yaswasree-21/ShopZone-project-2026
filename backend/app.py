from dotenv import load_dotenv
import os
from flask import Flask, render_template, session, redirect, request, url_for,flash
import mysql.connector
import difflib
import re

load_dotenv()

app = Flask(__name__)
app.secret_key = 'shopzone_secret_key'  # Required for session management

mydb = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    port=int(os.getenv("DB_PORT"))
)
@app.context_processor
def delivery_address_context():

    user_id = session.get("user_id")

    addresses = []
    selected_address = None

    cursor = mydb.cursor(dictionary=True)

    if user_id:
        cursor.execute(
            "SELECT * FROM user_addresses WHERE user_id = %s",
            (user_id,)
        )
        addresses = cursor.fetchall()

    selected_address_id = session.get("selected_address_id")

    if selected_address_id:
        cursor.execute(
            "SELECT * FROM user_addresses WHERE id = %s",
            (selected_address_id,)
        )
        selected_address = cursor.fetchone()

    cursor.close()

    return {
        "addresses": addresses,
        "selected_address": selected_address
    }
@app.route("/")
def home():

    cursor = mydb.cursor(dictionary=True)

    # Get products
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    user_id = session.get("user_id")

    addresses = []
    selected_address = None

    if user_id:

        # Get saved addresses
        cursor.execute(
            "SELECT * FROM user_addresses WHERE user_id = %s",
            (user_id,)
        )

        addresses = cursor.fetchall()

        # Get currently selected address
        selected_address_id = session.get("selected_address_id")

        if selected_address_id:

            cursor.execute("""
                SELECT * FROM user_addresses
                WHERE id = %s AND user_id = %s
            """, (selected_address_id, user_id))

            selected_address = cursor.fetchone()

    cursor.close()

    return render_template(
        "index.html",
        products=products,
        addresses=addresses,
        selected_address=selected_address,
        active='home'
    )
@app.route("/search")
def search_products():

    search = request.args.get("q", "").lower().strip()

    cursor = mydb.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products")

    all_products = cursor.fetchall()

    cursor.close()

    # Remove spaces and special characters
    search_word = re.sub(r'[^a-z0-9]', '', search)

    # Search synonyms
    synonyms = {
        "shoe": ["sneakers", "footwear"],
        "shoes": ["sneakers", "footwear"],
        "sneaker": ["sneakers"],
        "headphone": ["headphones"],
        "phone": ["headphones"]
    }

    search_terms = [search_word]

    if search_word in synonyms:
        search_terms.extend(synonyms[search_word])

    products = []

    for product in all_products:

        product_name = product["name"].lower()

        product_word = re.sub(r'[^a-z0-9]', '', product_name)

        # Check exact or partial matching
        if any(term in product_word for term in search_terms):
            products.append(product)

        # Check spelling similarity
        else:
            similarity = difflib.SequenceMatcher(
                None, search_word, product_word
            ).ratio()

            if similarity >= 0.65:
                products.append(product)

    return render_template(
        "index.html",
        products=products,
        active="home",
        search=search
    )
@app.route("/select-delivery-address/<int:address_id>", methods=["POST"])
def select_delivery_address(address_id):

    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    cursor = mydb.cursor(dictionary=True)

    cursor.execute("""
        SELECT id FROM user_addresses
        WHERE id = %s AND user_id = %s
    """, (address_id, user_id))

    address = cursor.fetchone()

    cursor.close()

    if address:
        session["selected_address_id"] = address_id

    return redirect(url_for("home"))
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cursor = mydb.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s AND password = %s",
            (email, password)
        )

        user = cursor.fetchone()
        cursor.close()

        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("home"))

        else:
            return "Invalid email or password"

    return render_template("login.html")
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return render_template(
                "register.html",
                error="Passwords do not match!"
            )

        cursor = mydb.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            return render_template(
                "register.html",
                error="Email already registered!"
            )

        cursor.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (%s, %s, %s)
            """,
            (name, email, password)
        )

        mydb.commit()
        cursor.close()

        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/clothing")
def clothing():
    cursor = mydb.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products WHERE category_id = 1")

    products = cursor.fetchall()

    cursor.close()

    return render_template("index.html", products=products, active='clothing')

@app.route("/electronics")
def electronics():
    cursor = mydb.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products WHERE category_id = 2")

    products = cursor.fetchall()

    cursor.close()

    return render_template("index.html", products=products, active='electronics')
@app.route("/footwear")
def footwear():
    cursor = mydb.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products WHERE category_id=3")

    products = cursor.fetchall()

    cursor.close()

    return render_template("index.html", products=products, active='footwear')

# Add Product to Cart
# -------------------------
@app.route("/add-to-cart/<int:product_id>")
def add_to_cart(product_id):

    # Get current cart
    cart = session.get("cart", {})

    product_id = str(product_id)

    # Get product stock
    cursor = mydb.cursor(dictionary=True)

    cursor.execute(
        "SELECT stock FROM products WHERE id = %s",
        (product_id,)
    )

    product = cursor.fetchone()

    cursor.close()

    if not product:
        return "Product not found."

    # Current quantity in cart
    current_quantity = cart.get(product_id, 0)

    # Check stock
    if current_quantity >= product["stock"]:
        return "You cannot add more than the available stock."

    # Add product
    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    session["cart"] = cart

    return "Product added to cart!"

@app.route("/increase-quantity/<int:product_id>")
def increase_quantity(product_id):

    cart = session.get("cart", {})
    product_id = str(product_id)

    if product_id in cart:

        cursor = mydb.cursor(dictionary=True)

        cursor.execute(
            "SELECT stock FROM products WHERE id = %s",
            (product_id,)
        )

        product = cursor.fetchone()

        cursor.close()

        if product:

            # Don't allow quantity above available stock
            if cart[product_id] < product["stock"]:
                cart[product_id] += 1

    session["cart"] = cart

    return redirect(url_for("cart"))

@app.route("/decrease-quantity/<int:product_id>")
def decrease_quantity(product_id):
    cart=session.get("cart",{})

    product_id=str(product_id)

    if product_id in cart:
        cart[product_id]-=1
        if cart[product_id]<=0:
            del cart[product_id]
        session["cart"]=cart
        return redirect("/cart")
@app.route("/remove_from_cart/<int:product_id>")
def remove_from_cart(product_id):
    cart=session.get("cart",{})
    product_id=str(product_id)
    if product_id in cart:
        del cart[product_id]
        session["cart"]=cart
    return redirect("/cart")


# cart page-------------------

@app.route("/cart")
def cart():

    cart = session.get("cart", {})

    products = []
    cart_total=0
    cursor = mydb.cursor(dictionary=True)

    for product_id, quantity in cart.items():

        cursor.execute(
            "SELECT * FROM products WHERE id = %s",
            (product_id,)
        )

        product = cursor.fetchone()

        if product:
            product["quantity"] = quantity
            product["total"]= product["price"] * quantity
            cart_total += product["total"]
            products.append(product)  

    cursor.close()

    return render_template(
        "cart.html",
        products=products,cart_total=cart_total
    )

@app.route("/checkout", methods=["GET", "POST"])
def checkout():

    if request.method == "POST":

        # Customer details
        name = request.form["full_name"]
        phone = request.form["phone_number"]
        address = request.form["address"]
        city = request.form["city"]
        pincode = request.form["pincode"]

        # Logged-in user
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("login"))

        # Get cart
        cart = session.get("cart", {})

        if not cart:
            return "Your cart is empty."

        cursor = mydb.cursor(dictionary=True)

        cart_total = 0

        # 1. Check stock and calculate total

        for product_id, quantity in cart.items():

            cursor.execute(
                "SELECT price, stock FROM products WHERE id = %s",
                (product_id,)
            )

            product = cursor.fetchone()

            if product:

                if quantity > product["stock"]:
                    cursor.close()
                    return f"Not enough stock available for product ID {product_id}."

                cart_total += product["price"] * quantity

        # 2. Create order

        cursor.execute(
            """
            INSERT INTO orders
            (user_id, total_amount, status, name, phone, address, city, pincode)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                cart_total,
                "Placed",
                name,
                phone,
                address,
                city,
                pincode
            )
        )

        order_id = cursor.lastrowid

        # 3. Save order items and reduce stock

        for product_id, quantity in cart.items():

            cursor.execute(
                "SELECT price FROM products WHERE id = %s",
                (product_id,)
            )

            product = cursor.fetchone()

            if product:

                cursor.execute(
                    """
                    INSERT INTO order_items
                    (order_id, product_id, quantity, price)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        order_id,
                        product_id,
                        quantity,
                        product["price"]
                    )
                )

                cursor.execute(
                    """
                    UPDATE products
                    SET stock = stock - %s
                    WHERE id = %s
                    """,
                    (quantity, product_id)
                )

        db.commit()
        cursor.close()

        # 4. Clear cart

        session["cart"] = {}

        # 5. Show confirmation

        return render_template(
            "confirmation.html",
            name=name,
            phone=phone,
            address=address,
            city=city,
            pincode=pincode,
            cart_total=cart_total
        )

    # GET request: Redirect to cart

    return redirect(url_for("cart"))
@app.route("/my-orders")
def my_orders():

    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    cursor = mydb.cursor(dictionary=True)

    # Get user's orders
    cursor.execute(
        """
        SELECT *
        FROM orders
        WHERE user_id = %s
        ORDER BY order_date DESC
        """,
        (user_id,)
    )

    orders = cursor.fetchall()

    
    # Get products for each order
    for order in orders:

        cursor.execute(
            """
            SELECT
                order_items.quantity,
                order_items.price,
                products.name,
                products.image
            FROM order_items
            JOIN products
            ON order_items.product_id = products.id
            WHERE order_items.order_id = %s
            """,
            (order["id"],)
        )

        order["items"] = cursor.fetchall()

    cursor.close()

    return render_template("my_orders.html", orders=orders)
@app.route("/view-orders/<int:order_id>")
def view_order(order_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]

    # Fetch the selected order belonging to this user
    # and its order items from the database
    cursor = mydb.cursor(dictionary=True)
    
        # Get user's orders
    cursor.execute(
         """
        SELECT *
        FROM orders
        WHERE id = %s AND user_id = %s
        ORDER BY order_date DESC
        """,
        (order_id, user_id)
    )
    
    order = cursor.fetchone()

    if order is None:
        cursor.close()
        return "Order not found", 404


    
    # Get products for each order
   
    
    cursor.execute(
                """
                SELECT
                    order_items.quantity,
                    order_items.price,
                    products.name,
                    products.image
                FROM order_items
                JOIN products
                ON order_items.product_id = products.id
                WHERE order_items.order_id = %s
                """,
                (order_id,)
    )
    
    order["items"] = cursor.fetchall()
    
    cursor.close()
    

    return render_template("orders.html", order=order)
@app.route("/profile")
def profile():

    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    cursor = mydb.cursor(dictionary=True)

    # Get user details
    cursor.execute(
        "SELECT name, email FROM users WHERE id = %s",
        (user_id,)
    )

    user = cursor.fetchone()

    # Get saved addresses
    cursor.execute(
        "SELECT * FROM user_addresses WHERE user_id = %s",
        (user_id,)
    )

    addresses = cursor.fetchall()

    cursor.close()

    active_section = request.args.get("section", "profile")

    return render_template(
        "profile.html",
        user=user,
        addresses=addresses,
        active_section=active_section
    )

@app.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():

    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]

        cursor = mydb.cursor(dictionary=True)

        # Check duplicate email
        cursor.execute("""
            SELECT id FROM users
            WHERE email = %s AND id != %s
        """, (email, user_id))

        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()

            flash("This email is already registered!", "error")

            return redirect(url_for("profile", section="edit"))

        # Update profile
        cursor.execute("""
            UPDATE users
            SET name = %s, email = %s
            WHERE id = %s
        """, (name, email, user_id))

        mydb.commit()
        cursor.close()

        flash("Profile updated successfully!", "success")

        return redirect(url_for("profile", section="edit"))

    return redirect(url_for("profile", section="edit"))

@app.route("/my-addresses", methods=["GET", "POST"])
def my_addresses():

    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    if request.method == "POST":

        address_type = request.form["address_type"]
        full_name = request.form["full_name"]
        phone = request.form["phone"]
        address = request.form["address"]
        city = request.form["city"]
        pincode = request.form["pincode"]

        cursor = mydb.cursor()

        cursor.execute("""
            INSERT INTO user_addresses
            (user_id, address_type, full_name, phone, address, city, pincode)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            user_id, address_type, full_name, phone,
            address, city, pincode
        ))

        mydb.commit()
        cursor.close()

        return redirect(url_for("profile", section="addresses"))

    return redirect(url_for("profile", section="addresses"))
@app.route("/delete-address/<int:address_id>", methods=["POST"])
def delete_address(address_id):

    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    cursor = mydb.cursor()

    cursor.execute("""
        DELETE FROM user_addresses
        WHERE id = %s AND user_id = %s
    """, (address_id, user_id))

    mydb.commit()
    cursor.close()

    return redirect(url_for("profile", section="addresses"))
@app.route("/edit-address/<int:address_id>", methods=["POST"])
def edit_address(address_id):

    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    address_type = request.form["address_type"]
    full_name = request.form["full_name"]
    phone = request.form["phone"]
    address = request.form["address"]
    city = request.form["city"]
    pincode = request.form["pincode"]

    cursor = mydb.cursor()

    cursor.execute("""
        UPDATE user_addresses
        SET address_type = %s,
            full_name = %s,
            phone = %s,
            address = %s,
            city = %s,
            pincode = %s
        WHERE id = %s AND user_id = %s
    """, (
        address_type,
        full_name,
        phone,
        address,
        city,
        pincode,
        address_id,
        user_id
    ))

    mydb.commit()
    cursor.close()

    return redirect(url_for("profile", section="addresses"))
@app.route("/logout")
def logout():

    selected_address_id = session.get("selected_address_id")

    session.clear()

    if selected_address_id:
        session["selected_address_id"] = selected_address_id

    return redirect(url_for("home"))
if __name__ == "__main__":
    app.run(debug=True)

