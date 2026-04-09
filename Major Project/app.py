from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE CONNECTION ----------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- CREATE TABLE (RUN ON START) ----------------
def create_table():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price INTEGER,
        description TEXT,
        image TEXT
    )
    """)

    conn.commit()
    conn.close()

create_table()

# ---------------- INSERT SAMPLE PRODUCTS (RUN ONCE) ----------------
def insert_sample_data():
    conn = get_db()
    cursor = conn.cursor()

    # Check if data already exists
    count = cursor.execute("SELECT COUNT(*) FROM products").fetchone()[0]

    if count == 0:
        cursor.execute("INSERT INTO products (name, price, description, image) VALUES (?, ?, ?, ?)",
                       ("Headphones", 2000, "Good quality headphones", "headphones.png"))

        cursor.execute("INSERT INTO products (name, price, description, image) VALUES (?, ?, ?, ?)",
                       ("Laptop", 50000, "Powerful laptop", "laptop.png"))

        cursor.execute("INSERT INTO products (name, price, description, image) VALUES (?, ?, ?, ?)",
                       ("Phone", 15000, "Smartphone", "phone.jpg"))

        conn.commit()

    conn.close()

insert_sample_data()

# ---------------- HOME PAGE ----------------
@app.route("/")
def index():
    search = request.args.get("search")

    conn = get_db()

    if search:
        products = conn.execute(
            "SELECT * FROM products WHERE name LIKE ?",
            ('%' + search + '%',)
        ).fetchall()
    else:
        products = conn.execute("SELECT * FROM products").fetchall()

    conn.close()

    return render_template("index.html", products=products)

# ---------------- PRODUCT PAGE ----------------
@app.route("/product/<int:id>")
def product(id):
    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("product.html", product=product)

# ---------------- ADD TO CART ----------------
@app.route("/add_to_cart/<int:id>")
def add_to_cart(id):
    if "cart" not in session:
        session["cart"] = []

    session["cart"].append(id)
    session.modified = True

    return redirect(url_for("cart"))

# ---------------- CART PAGE ----------------
@app.route("/cart")
def cart():
    cart_items = session.get("cart", [])

    conn = get_db()
    products = []

    total = 0

    for item_id in cart_items:
        product = conn.execute("SELECT * FROM products WHERE id=?", (item_id,)).fetchone()
        if product:
            products.append(product)
            total += product["price"]

    conn.close()

    return render_template("cart.html", products=products, total=total)

# ---------------- REMOVE FROM CART ----------------
@app.route("/remove_from_cart/<int:id>")
def remove_from_cart(id):
    if "cart" in session:
        session["cart"].remove(id)
        session.modified = True

    return redirect(url_for("cart"))

# ---------------- CLEAR CART ----------------
@app.route("/clear_cart")
def clear_cart():
    session["cart"] = []
    return redirect(url_for("cart"))

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)