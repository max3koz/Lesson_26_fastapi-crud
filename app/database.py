from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# асинхронний engine
engine = create_async_engine(DATABASE_URL, echo=True, future=True)

# фабрика для асинхронних сесій
async_session_maker = sessionmaker(engine, class_=AsyncSession,
                                   expire_on_commit=False)


# створення таблиць (асинхронно)
async def init_db():
	async with engine.begin() as conn:
		await conn.run_sync(SQLModel.metadata.create_all)


# dependency для FastAPI
async def get_session() -> AsyncSession:
	async with async_session_maker() as session:
		yield session
