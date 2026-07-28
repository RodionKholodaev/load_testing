# schemas.py
from pydantic import BaseModel


class ForecastResponse(BaseModel):
    sku_id: int
    avg_daily_sales: float
    forecast_weekly: float


class StockResponse(BaseModel):
    sku_id: int
    current_stock: int


class OrderCreate(BaseModel):
    sku_id: int


class OrderResponse(BaseModel):
    id: int
    sku_id: int
    quantity: int