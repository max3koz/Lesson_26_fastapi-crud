from app.database import init_db
from app.routers import items
from fastapi import FastAPI

app = FastAPI(title="FastAPI CRUD Demo")

app.include_router(items.router, prefix="/items", tags=["items"])


@app.get("/")
async def root():
	return {"message": "Hello, FastAPI CRUD"}


@app.on_event("startup")
async def on_startup():
	await init_db()
