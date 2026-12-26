import random
from locust import HttpUser, between, task


class RevoShopUser(HttpUser):
    wait_time = between(1, 2)
    USER_ID = 4

    @task
    def sequential_order_journey(self):
        # 1. GET all products
        products_res = self.client.get("/products", name="GET /products")
        if products_res.status_code != 200:
            return

        products = products_res.json()
        if not isinstance(products, list) or len(products) == 0:
            return

        chosen = random.choice(products)
        product_id = chosen.get("id")
        if not product_id:
            return

        # 2. GET single product by ID
        single_res = self.client.get(
            f"/products/{product_id}",
            name="GET /products/<id>",
        )
        if single_res.status_code != 200:
            return

        # 3. POST a new order
        order_payload = {
            "user_id": self.USER_ID,
            "items": [{"product_id": product_id, "quantity": 1}],
        }
        create_res = self.client.post(
            "/orders",
            json=order_payload,
            name="POST /orders",
        )
        if create_res.status_code != 201:
            return

        created_order = create_res.json()
        order_id = created_order.get("id")
        if not order_id:
            return

        # 4. GET the created order
        self.client.get(
            f"/orders/{order_id}",
            name="GET /orders/<id>",
        )
