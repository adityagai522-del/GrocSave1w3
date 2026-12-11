from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from datetime import date, timedelta

app = Flask(__name__)
app.secret_key = "change-this-development-key"
DB_PATH = Path(__file__).with_name("grocsave.db")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS family (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            family_name TEXT NOT NULL,
            members INTEGER NOT NULL,
            children INTEGER NOT NULL,
            meals_per_day INTEGER NOT NULL,
            outside_meals_per_week INTEGER NOT NULL,
            diet TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS groceries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT NOT NULL,
            purchase_date TEXT NOT NULL,
            expiry_date TEXT,
            monthly_use REAL NOT NULL DEFAULT 0,
            notes TEXT
        );
        CREATE TABLE IF NOT EXISTS waste (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT NOT NULL,
            waste_date TEXT NOT NULL,
            reason TEXT
        );
        """)

@app.route("/")
def home():
    with db() as conn:
        family = conn.execute("SELECT * FROM family WHERE id=1").fetchone()
        groceries = conn.execute("SELECT * FROM groceries ORDER BY expiry_date").fetchall()
        waste_total = conn.execute("SELECT COALESCE(SUM(quantity),0) AS total FROM waste").fetchone()["total"]
    today = date.today()
    soon = []
    for item in groceries:
        if item["expiry_date"]:
            try:
                expiry = date.fromisoformat(item["expiry_date"])
                if today <= expiry <= today + timedelta(days=7):
                    soon.append(item)
            except ValueError:
                pass
    return render_template("index.html", family=family, groceries=groceries,
                           waste_total=waste_total, soon=soon)

@app.route("/family", methods=["GET", "POST"])
def family():
    if request.method == "POST":
        try:
            values = (
                request.form["family_name"].strip(),
                int(request.form["members"]),
                int(request.form["children"]),
                int(request.form["meals_per_day"]),
                int(request.form["outside_meals_per_week"]),
                request.form["diet"]
            )
            if not values[0] or values[1] < 1 or values[2] < 0 or values[2] > values[1]:
                raise ValueError
            with db() as conn:
                conn.execute("""INSERT OR REPLACE INTO family
                    (id,family_name,members,children,meals_per_day,outside_meals_per_week,diet)
                    VALUES (1,?,?,?,?,?,?)""", values)
            flash("Family profile saved.")
            return redirect(url_for("home"))
        except (ValueError, KeyError):
            flash("Please enter valid family details.")
    with db() as conn:
        current = conn.execute("SELECT * FROM family WHERE id=1").fetchone()
    return render_template("family.html", family=current)

@app.route("/inventory", methods=["GET", "POST"])
def inventory():
    if request.method == "POST":
        try:
            name = request.form["name"].strip()
            category = request.form["category"]
            quantity = float(request.form["quantity"])
            unit = request.form["unit"].strip()
            purchase_date = request.form["purchase_date"] or date.today().isoformat()
            expiry_date = request.form["expiry_date"] or None
            monthly_use = float(request.form["monthly_use"] or 0)
            notes = request.form["notes"].strip()
            if not name or quantity < 0 or monthly_use < 0 or not unit:
                raise ValueError
            with db() as conn:
                conn.execute("""INSERT INTO groceries
                    (name,category,quantity,unit,purchase_date,expiry_date,monthly_use,notes)
                    VALUES (?,?,?,?,?,?,?,?)""",
                    (name,category,quantity,unit,purchase_date,expiry_date,monthly_use,notes))
            flash("Grocery item added.")
            return redirect(url_for("inventory"))
        except (ValueError, KeyError):
            flash("Please check the grocery details.")
    with db() as conn:
        items = conn.execute("SELECT * FROM groceries ORDER BY expiry_date").fetchall()
    return render_template("inventory.html", items=items, today=date.today().isoformat())

@app.route("/consume/<int:item_id>", methods=["POST"])
def consume(item_id):
    try:
        used = float(request.form["used"])
        with db() as conn:
            item = conn.execute("SELECT * FROM groceries WHERE id=?", (item_id,)).fetchone()
            if item and used > 0 and used <= item["quantity"]:
                conn.execute("UPDATE groceries SET quantity=? WHERE id=?",
                             (item["quantity"] - used, item_id))
                flash("Consumption updated.")
            else:
                flash("Enter a quantity greater than zero and not more than stock.")
    except ValueError:
        flash("Enter a valid number.")
    return redirect(url_for("inventory"))

@app.route("/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    with db() as conn:
        conn.execute("DELETE FROM groceries WHERE id=?", (item_id,))
    flash("Item deleted.")
    return redirect(url_for("inventory"))

@app.route("/prediction")
def prediction():
    with db() as conn:
        items = conn.execute("SELECT * FROM groceries ORDER BY name").fetchall()
        family_data = conn.execute("SELECT * FROM family WHERE id=1").fetchone()
    suggestions = []
    for item in items:
        # Basic estimate: monthly use minus current stock, never below zero.
        need = max(0, item["monthly_use"] - item["quantity"])
        suggestions.append({"name": item["name"], "stock": item["quantity"],
                            "monthly_use": item["monthly_use"], "unit": item["unit"],
                            "need": round(need, 2)})
    return render_template("prediction.html", suggestions=suggestions, family=family_data)

@app.route("/nutrition")
def nutrition():
    foods = [
        ("Lentils / dal", "Protein, fibre, folate", "A source of plant protein; use in dal, khichdi or soups."),
        ("Spinach", "Folate, vitamin K, iron", "Can be added to dal, sabzi or paratha. Plant iron absorption improves with vitamin-C foods."),
        ("Milk / fortified alternatives", "Calcium, protein (varies)", "Can contribute calcium and protein; check labels for fortified alternatives."),
        ("Banana", "Carbohydrates, potassium, vitamin B6", "A convenient fruit; eat as a snack or add to porridge."),
        ("Carrot", "Beta-carotene (vitamin A precursor), fibre", "Can be eaten raw when washed well or cooked in sabzi."),
        ("Peanuts", "Protein, unsaturated fats", "Energy-dense food; avoid if anyone has a peanut allergy."),
        ("Rice / whole grains", "Carbohydrates; fibre varies", "Provide energy. Whole grains generally contain more fibre than refined grains.")
    ]
    return render_template("nutrition.html", foods=foods)

@app.route("/wellness")
def wellness():
    activities = [
        ("Gentle walking", "Start at a comfortable pace; use supportive footwear and a safe route.", "Stop if you feel pain, dizziness or unusual breathlessness."),
        ("Tadasana (Mountain Pose)", "Stand comfortably, feet grounded, shoulders relaxed; breathe normally.", "Do not force a stretch or lock your knees."),
        ("Vrikshasana (Tree Pose)", "Stand near a wall for support; place one foot against the opposite lower leg, not the knee.", "Skip or modify if balance is difficult."),
        ("Cat-Cow movement", "On hands and knees, gently alternate between a comfortable rounded and neutral back.", "Move slowly; avoid if it causes discomfort."),
        ("Seated breathing", "Sit comfortably and breathe gently and naturally for a minute or two.", "Do not hold your breath or force deep breathing.")
    ]
    return render_template("wellness.html", activities=activities)

@app.route("/waste", methods=["GET", "POST"])
def waste():
    if request.method == "POST":
        try:
            name = request.form["item_name"].strip()
            quantity = float(request.form["quantity"])
            unit = request.form["unit"].strip()
            waste_date = request.form["waste_date"] or date.today().isoformat()
            reason = request.form["reason"].strip()
            if not name or quantity <= 0 or not unit:
                raise ValueError
            with db() as conn:
                conn.execute("""INSERT INTO waste (item_name,quantity,unit,waste_date,reason)
                                VALUES (?,?,?,?,?)""",
                             (name,quantity,unit,waste_date,reason))
            flash("Waste record saved. Thanks for tracking it.")
            return redirect(url_for("waste"))
        except (ValueError, KeyError):
            flash("Please enter valid waste details.")
    with db() as conn:
        records = conn.execute("SELECT * FROM waste ORDER BY waste_date DESC").fetchall()
        total = conn.execute("SELECT COALESCE(SUM(quantity),0) AS total FROM waste").fetchone()["total"]
    return render_template("waste.html", records=records, total=round(total, 2),
                           today=date.today().isoformat())

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
