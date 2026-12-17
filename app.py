
from flask import Flask, render_template, request, redirect, url_for, flash
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "skincare_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, "users.json")
PRODUCTS_FILE = os.path.join(BASE_DIR, "products.json")


# Read JSON
def read_json(filename):
    if not os.path.exists(filename):
        return []

    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


# Save JSON
def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# About Page
@app.route("/about")
def about():
    return render_template("about.html")


# Quiz Page
@app.route("/quiz", methods=["GET", "POST"])
def quiz():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        oiliness = request.form.get("oiliness")
        tightness = request.form.get("tightness")
        sensitivity = request.form.get("sensitivity")

        if not name or oiliness not in ["oily", "combination", "normal"] \
                or tightness not in ["yes", "no"] \
                or sensitivity not in ["yes", "no"]:

            flash("Please answer all questions.")
            return redirect(url_for("quiz"))

        # Skin Type Analysis
        if oiliness == "oily":
            skin_type = "Oily Skin"

        elif oiliness == "combination":
            skin_type = "Combination Skin"

        elif tightness == "yes":
            skin_type = "Dry Skin"

        else:
            skin_type = "Normal Skin"

        # Skincare Routine
        routines = {
            "Oily Skin": [
                "Gentle Foaming Cleanser",
                "Lightweight Moisturizer",
                "SPF 30+ Sunscreen"
            ],

            "Dry Skin": [
                "Hydrating Cleanser",
                "Rich Moisturizer",
                "SPF 30+ Sunscreen"
            ],

            "Combination Skin": [
                "Balanced Cleanser",
                "Lightweight Moisturizer",
                "SPF 30+ Sunscreen"
            ],

            "Normal Skin": [
                "Gentle Cleanser",
                "Daily Moisturizer",
                "SPF 30+ Sunscreen"
            ]
        }

        routine = routines[skin_type]

        user = {
            "id": max(
                [u.get("id", 0) for u in read_json(USERS_FILE)],
                default=0
            ) + 1,
            "name": name,
            "oiliness": oiliness,
            "tightness": tightness,
            "sensitivity": sensitivity,
            "skin_type": skin_type,
            "routine": routine,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Save User
        users = read_json(USERS_FILE)
        users.append(user)
        save_json(USERS_FILE, users)

        return render_template("result.html", user=user)

    return render_template("quiz.html")


# Tips Page
@app.route("/tips")
def tips():
    return render_template("tips.html")


# Products Page
@app.route("/products")
def products():

    all_products = read_json(PRODUCTS_FILE)

    category = request.args.get("category", "all")

    if category != "all":
        all_products = [
            p for p in all_products
            if category in p.get("skin_types", [])
            or "all" in p.get("skin_types", [])
        ]

    return render_template(
        "products.html",
        products=all_products,
        category=category
    )


# Admin Dashboard
@app.route("/dashboard")
def dashboard():

    users = read_json(USERS_FILE)

    search = request.args.get("search", "").lower().strip()

    if search:
        users = [
            u for u in users
            if search in u["name"].lower()
            or search in u["skin_type"].lower()
        ]

    return render_template(
        "dashboard.html",
        users=list(reversed(users)),
        total=len(read_json(USERS_FILE)),
        search=search
    )


# User Details
@app.route("/user/<int:user_id>")
def user_details(user_id):

    users = read_json(USERS_FILE)

    user = next(
        (u for u in users if u["id"] == user_id),
        None
    )

    if user is None:
        return "User not found", 404

    return render_template("user_details.html", user=user)


# Delete User
@app.route("/delete/<int:user_id>", methods=["POST"])
def delete_user(user_id):

    users = read_json(USERS_FILE)

    users = [
        u for u in users
        if u["id"] != user_id
    ]

    save_json(USERS_FILE, users)

    flash("User deleted successfully!")

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
