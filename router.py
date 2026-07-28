# endpoints.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date, timedelta

from database import get_db
from models import SKU, SalesHistory, Order
from schemas import ForecastResponse, StockResponse, OrderCreate, OrderResponse

router = APIRouter()


@router.get("/forecast/{sku_id}", response_model=ForecastResponse)
async def get_forecast(sku_id: int, db: AsyncSession = Depends(get_db)):
    sku = await db.get(SKU, sku_id)
    if sku is None:
        raise HTTPException(404, "SKU not found")

    cutoff = date.today() - timedelta(days=30)
    stmt = select(SalesHistory.quantity).where(
        SalesHistory.sku_id == sku_id, SalesHistory.sale_date >= cutoff
    )
    result = await db.execute(stmt)
    quantities = result.scalars().all()

    avg_daily = sum(quantities) / len(quantities) if quantities else 0.0
    return ForecastResponse(
        sku_id=sku_id,
        avg_daily_sales=round(avg_daily, 2),
        forecast_weekly=round(avg_daily * 7, 2),
    )


@router.get("/stock/{sku_id}", response_model=StockResponse)
async def get_stock(sku_id: int, db: AsyncSession = Depends(get_db)):
    sku = await db.get(SKU, sku_id)
    if sku is None:
        raise HTTPException(404, "SKU not found")
    return StockResponse(sku_id=sku_id, current_stock=sku.current_stock)


@router.post("/replenishment/order", response_model=OrderResponse)
async def create_order(payload: OrderCreate, db: AsyncSession = Depends(get_db)):
    sku = await db.get(SKU, payload.sku_id)
    if sku is None:
        raise HTTPException(404, "SKU not found")

    cutoff = date.today() - timedelta(days=30)
    stmt = select(SalesHistory.quantity).where(
        SalesHistory.sku_id == sku.id, SalesHistory.sale_date >= cutoff
    )
    result = await db.execute(stmt)
    quantities = result.scalars().all()
    avg_daily = sum(quantities) / len(quantities) if quantities else 0.0

    raw_qty = avg_daily * sku.lead_time_days - sku.current_stock
    order_qty = max(0, round(raw_qty))

    order = Order(sku_id=sku.id, quantity=order_qty)
    db.add(order)
    await db.commit()
    await db.refresh(order)

    return OrderResponse(id=order.id, sku_id=order.sku_id, quantity=order.quantity)