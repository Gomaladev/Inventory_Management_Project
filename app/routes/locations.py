from flask import Blueprint, render_template, request, redirect
from app.database import get_db

locations_bp = Blueprint("locations", __name__, url_prefix="/locations")

@locations_bp.route("/")
def view_locations():
    db = get_db()
    locs = db.execute("SELECT * FROM Location").fetchall()
    return render_template("locations.html", locations=locs)

@locations_bp.route("/add", methods=["GET", "POST"])
def add_location():
    db = get_db()
    if request.method == "POST":
        lid = request.form["location_id"]
        name = request.form["name"]
        db.execute("INSERT INTO Location VALUES (?, ?)", (lid, name))
        db.commit()
        return redirect("/locations/")

    return render_template("location_form.html", location=None)

@locations_bp.route("/edit/<location_id>", methods=["GET", "POST"])
def edit_location(location_id):
    db = get_db()
    location = db.execute("SELECT * FROM Location WHERE location_id = ?", (location_id,)).fetchone()

    if request.method == "POST":
        name = request.form["name"]
        db.execute("UPDATE Location SET name = ? WHERE location_id = ?", (name, location_id))
        db.commit()
        return redirect("/locations/")

    return render_template("location_form.html", location=location)