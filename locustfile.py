import random
from locust import HttpUser, task, between

# описание виртуального пользователя
class StoreUser(HttpUser):

    # сколько пользователь ждет между действиями (в секундах)
    wait_time = between(0.2, 1.0)

    # действия пользователя
    # цифра - весь конкретного действия (чем больше цифра, тем более вероятно действие)
    @task(10)
    def forecast(self):
        # получаем случайный id товара
        sku_id = random.randint(1, 1000)
        # получаем предсказание с эндпоинта
        # name="/forecast/[sku_id]" - говорим Locust, что запросы вида:
        # /forecast/{sku_id} идут на один эндпоинт с названием /forecast/[sku_id]
        self.client.get(f"/forecast/{sku_id}", name="/forecast/[sku_id]")

    @task(5)
    def stock(self):
        sku_id = random.randint(1, 1000)
        self.client.get(f"/stock/{sku_id}", name="/stock/[sku_id]")

    @task(1)
    def order(self):
        sku_id = random.randint(1, 1000)
        self.client.post(
            "/replenishment/order",
            json={"sku_id": sku_id},
            name="/replenishment/order",
        )
