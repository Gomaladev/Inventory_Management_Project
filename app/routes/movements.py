from flask import Blueprint, render_template, request, redirect
from app.database import get_db
import datetime

movements_bp = Blueprint("movements", __name__, url_prefix="/movements")

@movements_bp.route("/")
def view_movements():
    db = get_db()
    sql = """
    SELECT 
        m.movement_id,
        m.timestamp,
        p.name AS product_name,
        fl.name AS from_location_name,
        tl.name AS to_location_name,
        m.qty
    FROM ProductMovement m
    LEFT JOIN Product p ON m.product_id = p.product_id
    LEFT JOIN Location fl ON m.from_location = fl.location_id
    LEFT JOIN Location tl ON m.to_location = tl.location_id
    ORDER BY m.movement_id DESC;
    """
    moves = db.execute(sql).fetchall()
    return render_template("movements.html", movements=moves)

@movements_bp.route("/add", methods=["GET", "POST"])
def add_movement():
    db = get_db()
    products = db.execute("SELECT * FROM Product").fetchall()
    locations = db.execute("SELECT * FROM Location").fetchall()
    if request.method == "POST":
        product_id = request.form["product_id"]
        qty = request.form["qty"]
        from_loc = request.form["from_location"]
        to_loc = request.form["to_location"]
        db.execute(
            """
            INSERT INTO ProductMovement (timestamp, from_location, to_location, product_id, qty)
            VALUES (?, ?, ?, ?, ?)
            """,
            (datetime.datetime.now(), from_loc, to_loc, product_id, qty),
        )
        db.commit()
        return redirect("/movements/")
    return render_template("movement_form.html",
                           movement=None,
                           products=products,
                           locations=locations)

@movements_bp.route("/edit/<movement_id>", methods=["GET", "POST"])
def edit_movement(movement_id):
    db = get_db()

    movement = db.execute(
        "SELECT * FROM ProductMovement WHERE movement_id = ?",
        (movement_id,)
    ).fetchone()
    products = db.execute("SELECT * FROM Product").fetchall()
    locations = db.execute("SELECT * FROM Location").fetchall()
    if request.method == "POST":
        product_id = request.form["product_id"]
        qty = request.form["qty"]
        from_loc = request.form["from_location"]
        to_loc = request.form["to_location"]

        db.execute("""
            UPDATE ProductMovement
            SET product_id = ?, qty = ?, from_location = ?, to_location = ?
            WHERE movement_id = ?
        """, (product_id, qty, from_loc, to_loc, movement_id))
        db.commit()

        return redirect("/movements/")

    return render_template("movement_form.html",
                           movement=movement,
                           products=products,
                           locations=locations)

@movements_bp.route("/report")
def report():
    db = get_db()
    sql = """
    SELECT
        p.name AS product,
        l.name AS location,
        SUM(CASE WHEN m.to_location = l.location_id THEN m.qty ELSE 0 END) -
        SUM(CASE WHEN m.from_location = l.location_id THEN m.qty ELSE 0 END)
        AS balance
    FROM Product p
    CROSS JOIN Location l
    LEFT JOIN ProductMovement m ON p.product_id = m.product_id
    GROUP BY p.name, l.name;
    """

    data = db.execute(sql).fetchall()
    return render_template("report.html", data=data)