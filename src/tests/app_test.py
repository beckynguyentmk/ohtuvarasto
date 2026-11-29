import unittest

from app import create_app


class TestWarehouseApp(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def create_warehouse(self, name="Main", capacity="10"):
        return self.client.post(
            "/warehouses",
            data={"name": name, "capacity": capacity},
        )

    def test_create_and_list_multiple_warehouses(self):
        self.create_warehouse()
        self.create_warehouse("Spare", "20")

        response = self.client.get("/")

        self.assertIn(b"Main", response.data)
        self.assertIn(b"Spare", response.data)
        self.assertIn(b"Current inventory", response.data)

    def test_add_products_within_capacity(self):
        self.create_warehouse()

        response = self.client.post(
            "/inventory/add",
            data={"warehouse": "Main", "amount": "8"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.app.config["WAREHOUSES"]["Main"].saldo, 8)

    def test_reject_adding_more_than_capacity(self):
        self.create_warehouse()

        response = self.client.post(
            "/inventory/add",
            data={"warehouse": "Main", "amount": "11"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.app.config["WAREHOUSES"]["Main"].saldo, 0)

    def test_remove_products_from_selected_warehouse(self):
        self.create_warehouse()
        self.create_warehouse("Spare", "20")
        self.client.post(
            "/inventory/add",
            data={"warehouse": "Main", "amount": "8"},
        )

        response = self.client.post(
            "/inventory/remove",
            data={"warehouse": "Main", "amount": "3"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.app.config["WAREHOUSES"]["Main"].saldo, 5)
        self.assertEqual(self.app.config["WAREHOUSES"]["Spare"].saldo, 0)

    def test_reject_removing_more_than_inventory(self):
        self.create_warehouse()
        self.client.post(
            "/inventory/add",
            data={"warehouse": "Main", "amount": "3"},
        )

        response = self.client.post(
            "/inventory/remove",
            data={"warehouse": "Main", "amount": "4"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.app.config["WAREHOUSES"]["Main"].saldo, 3)

    def test_reject_invalid_warehouse(self):
        self.create_warehouse()

        response = self.client.post(
            "/inventory/add",
            data={"warehouse": "missing", "amount": "1"},
        )
        self.assertEqual(response.status_code, 400)

    def test_reject_invalid_amounts_for_add_and_remove(self):
        self.create_warehouse()
        self.client.post(
            "/inventory/add",
            data={"warehouse": "Main", "amount": "5"},
        )
        warehouse = self.app.config["WAREHOUSES"]["Main"]

        invalid_amounts = ("", " ", "not-a-number", "-1", "0", "nan", "inf", "-inf")
        for operation in ("add", "remove"):
            for amount in invalid_amounts:
                with self.subTest(operation=operation, amount=amount):
                    response = self.client.post(
                        f"/inventory/{operation}",
                        data={"warehouse": "Main", "amount": amount},
                    )

                    self.assertEqual(response.status_code, 400)
                    self.assertEqual(warehouse.saldo, 5)

            with self.subTest(operation=operation, amount="missing"):
                response = self.client.post(
                    f"/inventory/{operation}",
                    data={"warehouse": "Main"},
                )

                self.assertEqual(response.status_code, 400)
                self.assertEqual(warehouse.saldo, 5)
