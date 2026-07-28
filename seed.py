# seed.py
import asyncio
import random
from datetime import date, timedelta

from sqlalchemy import insert

from database import engine, AsyncSessionLocal
from models import Base, SKU, SalesHistory

random.seed(42)  # фиксируем seed — датасет должен быть одинаковым между baseline и optimized прогонами

NUM_SKUS = 1000
HISTORY_DAYS = 90
CHUNK_SIZE = 5000
CATEGORIES = ["dairy", "produce", "beverages", "snacks", "household", "frozen", "bakery"]


async def reset_schema():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


async def seed_skus(session) -> dict[int, float]:
    skus_payload = []
    base_demand_by_id = {}

    for i in range(1, NUM_SKUS + 1):
        base_demand = random.uniform(2, 40)  # средний дневной спрос, разный по товарам
        base_demand_by_id[i] = base_demand
        skus_payload.append({
            "id": i,
            "code": f"SKU-{i:05d}",
            "name": f"Product {i}",
            "category": random.choice(CATEGORIES),
            "lead_time_days": random.choice([3, 5, 7, 10, 14]),
            "current_stock": round(base_demand * random.uniform(2, 8)),
        })

    await session.execute(insert(SKU), skus_payload)
    return base_demand_by_id


async def seed_sales_history(session, base_demand_by_id: dict[int, float]):
    today = date.today()
    rows = []

    for sku_id, base in base_demand_by_id.items():
        for day_offset in range(HISTORY_DAYS, 0, -1):
            sale_date = today - timedelta(days=day_offset)
            weekday_factor = 1.3 if sale_date.weekday() >= 5 else 1.0  # выходные — выше спрос
            noise = random.gauss(1.0, 0.25)  # шум ±25%, чтобы среднее не было константой
            qty = max(0, round(base * weekday_factor * noise))
            rows.append({"sku_id": sku_id, "sale_date": sale_date, "quantity": qty})

    for i in range(0, len(rows), CHUNK_SIZE):
        await session.execute(insert(SalesHistory), rows[i : i + CHUNK_SIZE])


async def main():
    await reset_schema()
    async with AsyncSessionLocal() as session:
        base_demand_by_id = await seed_skus(session)
        await seed_sales_history(session, base_demand_by_id)
        await session.commit()

    print(f"Seeded {NUM_SKUS} SKUs and {NUM_SKUS * HISTORY_DAYS} sales_history rows.")


if __name__ == "__main__":
    asyncio.run(main())