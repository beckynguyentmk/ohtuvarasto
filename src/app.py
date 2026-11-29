import math

from flask import Flask, redirect, render_template, request, url_for

from varasto import Varasto


def create_app():
    app = Flask(__name__)
    app.config["WAREHOUSES"] = {}

    def render(message=None, status=200):
        return render_template(
            "index.html",
            warehouses=app.config["WAREHOUSES"],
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

    @app.get("/")
    def index():
        return render()

    @app.post("/warehouses")
    def create_warehouse():
        name = request.form.get("name", "").strip()
        try:
            capacity = float(request.form.get("capacity", ""))
        except ValueError:
            return render("Enter a valid capacity.", 400)
        if not name or not math.isfinite(capacity) or capacity < 0:
            return render("Enter a name and a non-negative capacity.", 400)
        if name in app.config["WAREHOUSES"]:
            return render("A warehouse with that name already exists.", 400)

        app.config["WAREHOUSES"][name] = Varasto(capacity)
        return redirect(url_for("index"))

    @app.post("/inventory/add")
    def add_products():
        warehouse = app.config["WAREHOUSES"].get(request.form.get("warehouse"))
        amount = parse_amount(request.form.get("amount"))
        if warehouse is None or amount is None:
            return render("Select a warehouse and enter a positive amount.", 400)
        if amount > warehouse.paljonko_mahtuu():
            return render("The amount exceeds the warehouse's available capacity.", 400)

        warehouse.lisaa_varastoon(amount)
        return redirect(url_for("index"))

    @app.post("/inventory/remove")
    def remove_products():
        warehouse = app.config["WAREHOUSES"].get(request.form.get("warehouse"))
        amount = parse_amount(request.form.get("amount"))
        if warehouse is None or amount is None:
            return render("Select a warehouse and enter a positive amount.", 400)
        if amount > warehouse.saldo:
            return render("The amount exceeds the warehouse's current inventory.", 400)

        warehouse.ota_varastosta(amount)
        return redirect(url_for("index"))

    return app


app = create_app()
