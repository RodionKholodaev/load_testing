# models.py
from datetime import date, datetime
from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class SKU(Base):
    __tablename__ = "sku"

    id: Mapped[int] = mapped_column(primary_key=True)
    # уникальный "человеческий" код товара, отдельно от PK —
    # PK используется для FK и джойнов, code — для внешних систем/людей
    code: Mapped[str] = mapped_column(unique=True, index=True)
    name: Mapped[str]
    category: Mapped[str] = mapped_column(index=True)

    # среднее время поставки в днях — нужно для расчёта объёма пополнения
    lead_time_days: Mapped[int] = mapped_column(default=7)
    # текущий остаток на складе магазина
    current_stock: Mapped[int] = mapped_column(default=0)

    sales: Mapped[list["SalesHistory"]] = relationship(back_populates="sku")
    orders: Mapped[list["Order"]] = relationship(back_populates="sku")


class SalesHistory(Base):
    __tablename__ = "sales_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    # sku_id намеренно БЕЗ index=True в первой версии —
    # это и есть узкое место, которое ты будешь чинить
    sku_id: Mapped[int] = mapped_column(ForeignKey("sku.id"))
    sale_date: Mapped[date]
    quantity: Mapped[int]

    sku: Mapped["SKU"] = relationship(back_populates="sales")


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    sku_id: Mapped[int] = mapped_column(ForeignKey("sku.id"), index=True)
    quantity: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    sku: Mapped["SKU"] = relationship(back_populates="orders")