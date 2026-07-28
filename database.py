# database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

# aiosqlite — асинхронный DBAPI-драйвер для sqlite, нужен отдельно:
# pip install aiosqlite
DATABASE_URL = "sqlite+aiosqlite:///./retail.db"

engine = create_async_engine(DATABASE_URL)
# expire_on_commit=False — иначе после db.commit() любое обращение
# к атрибутам объекта (например order.quantity в ответе) вызовет
# скрытый ленивый SELECT, а на AsyncSession ленивая загрузка вне
# await-контекста просто упадёт с MissingGreenlet
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session