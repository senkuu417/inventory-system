from flask import Flask, request, redirect, render_template_string
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE SETUP ----------------
def init_db():
    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    # Products table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        category TEXT,
        quantity INTEGER,
        price REAL
    )
    """)

    # Sales table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        quantity_sold INTEGER,
        price_sold REAL,
        sold_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- HTML TEMPLATE ----------------
base_html = """
<!DOCTYPE html>
<html>
<head>
    <title>Inventory System</title>
    <style>
        body {
            font-family: Arial;
            max-width: 1000px;
            margin: auto;
            padding: 20px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        th, td {
            border: 1px solid black;
            padding: 8px;
            text-align: center;
        }

        a {
            margin: 0 5px;
        }

        button {
            padding: 5px 10px;
        }
    </style>
</head>
<body>

<h1>Inventory System</h1>

<a href="/">Home</a> |
<a href="/add">Add Product</a> |
<a href="/view">View Products</a> |
<a href="/search">Search Product</a> |
<a href="/sell">Sell Product</a> |
<a href="/sales">Sales History</a>

<hr>

{{ content|safe }}

</body>
</html>
"""

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template_string(
        base_html,
        content="<h2>Welcome to Inventory Management System</h2>"
    )

# ---------------- ADD PRODUCT ----------------
@app.route("/add", methods=["GET", "POST"])
def add():

    if request.method == "POST":
        name = request.form["name"]
        category = request.form["category"]
        quantity = int(request.form["quantity"])
        price = float(request.form["price"])

        conn = sqlite3.connect("inventory.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO products(name, category, quantity, price)
        VALUES (?, ?, ?, ?)
        """, (name, category, quantity, price))

        conn.commit()
        conn.close()

        return redirect("/view")

    html = """
    <h2>Add Product</h2>

    <form method="POST">
        Name:<br>
        <input name="name" required><br><br>

        Category:<br>
        <input name="category" required><br><br>

        Quantity:<br>
        <input type="number" name="quantity" min="0" required><br><br>

        Price (PHP):<br>
        <input type="number" name="price" step="0.01" min="0" required><br><br>

        <button type="submit">Add Product</button>
    </form>
    """

    return render_template_string(base_html, content=html)

# ---------------- VIEW PRODUCTS ----------------
@app.route("/view")
def view():

    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    conn.close()

    html = """
    <h2>All Products</h2>

    <table>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Category</th>
            <th>Quantity</th>
            <th>Price</th>
            <th>Actions</th>
        </tr>
    """

    for p in products:
        html += f"""
        <tr>
            <td>{p[0]}</td>
            <td>{p[1]}</td>
            <td>{p[2]}</td>
            <td>{p[3]}</td>
            <td>₱{p[4]:.2f}</td>
            <td>
                <a href="/edit/{p[0]}">Edit</a> |
                <a href="/delete/{p[0]}">Delete</a>
            </td>
        </tr>
        """

    html += "</table>"

    return render_template_string(base_html, content=html)

# ---------------- EDIT PRODUCT ----------------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products WHERE id=?", (id,))
    product = cursor.fetchone()

    if not product:
        conn.close()
        return "Product not found."

    if request.method == "POST":
        name = request.form["name"]
        category = request.form["category"]
        quantity = int(request.form["quantity"])
        price = float(request.form["price"])

        cursor.execute("""
        UPDATE products
        SET name=?, category=?, quantity=?, price=?
        WHERE id=?
        """, (name, category, quantity, price, id))

        conn.commit()
        conn.close()

        return redirect("/view")

    conn.close()

    html = f"""
    <h2>Edit Product</h2>

    <form method="POST">

        Name:<br>
        <input name="name" value="{product[1]}" required><br><br>

        Category:<br>
        <input name="category" value="{product[2]}" required><br><br>

        Quantity:<br>
        <input type="number" name="quantity" value="{product[3]}" required><br><br>

        Price:<br>
        <input type="number" step="0.01" name="price" value="{product[4]}" required><br><br>

        <button type="submit">Save Changes</button>

    </form>
    """

    return render_template_string(base_html, content=html)

# ---------------- DELETE PRODUCT ----------------
@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM products WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/view")

# ---------------- SEARCH PRODUCT ----------------
@app.route("/search", methods=["GET", "POST"])
def search():

    results = []

    if request.method == "POST":
        keyword = request.form["keyword"]

        conn = sqlite3.connect("inventory.db")
        cursor = conn.cursor()

        cursor.execute("""
        SELECT * FROM products
        WHERE name LIKE ?
        """, ('%' + keyword + '%',))

        results = cursor.fetchall()
        conn.close()

    html = """
    <h2>Search Product</h2>

    <form method="POST">
        <input name="keyword" placeholder="Enter product name" required>
        <button type="submit">Search</button>
    </form>

    <br>
    """

    if results:
        html += """
        <table>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Category</th>
            <th>Quantity</th>
            <th>Price</th>
        </tr>
        """

        for r in results:
            html += f"""
            <tr>
                <td>{r[0]}</td>
                <td>{r[1]}</td>
                <td>{r[2]}</td>
                <td>{r[3]}</td>
                <td>₱{r[4]:.2f}</td>
            </tr>
            """

        html += "</table>"

    elif request.method == "POST":
        html += "<p>No products found.</p>"

    return render_template_string(base_html, content=html)

# ---------------- SELL PRODUCT ----------------
@app.route("/sell", methods=["GET", "POST"])
def sell():

    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, name, quantity, price
    FROM products
    """)

    products = cursor.fetchall()

    if request.method == "POST":

        product_id = int(request.form["product_id"])
        sold_qty = int(request.form["quantity"])
        sale_price = float(request.form["price"])

        cursor.execute(
            "SELECT quantity FROM products WHERE id=?",
            (product_id,)
        )

        current_qty = cursor.fetchone()[0]

        if sold_qty > current_qty:
            conn.close()

            return render_template_string(
                base_html,
                content=f"<h3>Not enough stock! Available: {current_qty}</h3>"
            )

        cursor.execute("""
        UPDATE products
        SET quantity = quantity - ?
        WHERE id = ?
        """, (sold_qty, product_id))

        cursor.execute("""
        INSERT INTO sales(product_id, quantity_sold, price_sold)
        VALUES (?, ?, ?)
        """, (product_id, sold_qty, sale_price))

        conn.commit()
        conn.close()

        return redirect("/sales")

    html = """
    <h2>Sell Product</h2>

    <form method="POST">

    Product:<br>

    <select name="product_id">
    """

    for p in products:
        html += f"""
        <option value="{p[0]}">
            {p[1]} (Stock: {p[2]}, Price: ₱{p[3]:.2f})
        </option>
        """

    html += """
    </select>

    <br><br>

    Quantity:<br>
    <input type="number" name="quantity" min="1" required>

    <br><br>

    Selling Price:<br>
    <input type="number" name="price" step="0.01" required>

    <br><br>

    <button type="submit">Sell Product</button>

    </form>
    """

    conn.close()

    return render_template_string(base_html, content=html)

# ---------------- SALES HISTORY ----------------
@app.route("/sales")
def sales():

    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        sales.id,
        products.name,
        sales.quantity_sold,
        sales.price_sold,
        sales.sold_at
    FROM sales
    JOIN products
    ON products.id = sales.product_id
    ORDER BY sales.id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    html = """
    <h2>Sales History</h2>

    <table>
    <tr>
        <th>ID</th>
        <th>Product</th>
        <th>Qty Sold</th>
        <th>Price</th>
        <th>Date</th>
    </tr>
    """

    for row in rows:
        html += f"""
        <tr>
            <td>{row[0]}</td>
            <td>{row[1]}</td>
            <td>{row[2]}</td>
            <td>₱{row[3]:.2f}</td>
            <td>{row[4]}</td>
        </tr>
        """

    html += "</table>"

    return render_template_string(base_html, content=html)
# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)