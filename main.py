# main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from database import engine
from models import Base
from router import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        # run_sync нужен, потому что Base.metadata.create_all —
        # синхронная функция; conn.run_sync прогоняет её на этом
        # же соединении внутри async-контекста
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)