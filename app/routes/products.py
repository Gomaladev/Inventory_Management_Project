from flask import Blueprint, render_template, request, redirect
from app.database import get_db

products_bp = Blueprint("products", __name__, url_prefix="/products")

@products_bp.route("/")
def view_products():
    db = get_db()
    products = db.execute("SELECT * FROM Product").fetchall()
    return render_template("products.html", products=products)

@products_bp.route("/add", methods=["GET", "POST"])
def add_product():
    db = get_db()
    if request.method == "POST":
        pid = request.form["product_id"]
        name = request.form["name"]
        db.execute("INSERT INTO Product VALUES (?, ?)", (pid, name))
        db.commit()
        return redirect("/products/")

    return render_template("product_form.html", product=None)

@products_bp.route("/edit/<product_id>", methods=["GET", "POST"])
def edit_product(product_id):
    db = get_db()

    product = db.execute("SELECT * FROM Product WHERE product_id = ?", (product_id,)).fetchone()

    if request.method == "POST":
        name = request.form["name"]
        db.execute("UPDATE Product SET name = ? WHERE product_id = ?", (name, product_id))
        db.commit()
        return redirect("/products/")

    return render_template("product_form.html", product=product)