import math

from flask import (
    Blueprint,
    Flask,
    current_app,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto


warehouse = Blueprint("warehouse", __name__)


def render(message=None, status=200):
    return render_template(
        "index.html",
        warehouses=current_app.config["WAREHOUSES"],
        message=message,
    ), status


def parse_amount(value):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(amount) or amount <= 0:
        return None
    return amount


@warehouse.get("/")
def index():
    return render()


@warehouse.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    try:
        capacity = float(request.form.get("capacity", ""))
    except ValueError:
        return render("Enter a valid capacity.", 400)
    warehouses = current_app.config["WAREHOUSES"]
    invalid_capacity = not math.isfinite(capacity) or capacity < 0
    if not name or invalid_capacity:
        return render("Enter a name and a non-negative capacity.", 400)
    if name in warehouses:
        return render("A warehouse with that name already exists.", 400)

    warehouses[name] = Varasto(capacity)
    return redirect(url_for("warehouse.index"))


@warehouse.post("/inventory/add")
def add_products():
    inventory = current_app.config["WAREHOUSES"].get(
        request.form.get("warehouse")
    )
    amount = parse_amount(request.form.get("amount"))
    if inventory is None or amount is None:
        return render(
            "Select a warehouse and enter a positive amount.", 400
        )
    if amount > inventory.paljonko_mahtuu():
        return render(
            "The amount exceeds the warehouse's available capacity.", 400
        )

    inventory.lisaa_varastoon(amount)
    return redirect(url_for("warehouse.index"))


@warehouse.post("/inventory/remove")
def remove_products():
    inventory = current_app.config["WAREHOUSES"].get(
        request.form.get("warehouse")
    )
    amount = parse_amount(request.form.get("amount"))
    if inventory is None or amount is None:
        return render(
            "Select a warehouse and enter a positive amount.", 400
        )
    if amount > inventory.saldo:
        return render(
            "The amount exceeds the warehouse's current inventory.", 400
        )

    inventory.ota_varastosta(amount)
    return redirect(url_for("warehouse.index"))


def create_app():
    flask_app = Flask(__name__)
    flask_app.config["WAREHOUSES"] = {}
    flask_app.register_blueprint(warehouse)
    return flask_app


application = create_app()
