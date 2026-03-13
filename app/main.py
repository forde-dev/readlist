import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import DATABASE_PATH, init_db
from app.routes.categories import router as categories_router
from app.routes.links import router as links_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    await init_db()
    yield


app = FastAPI(title="Readlist API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(categories_router)
app.include_router(links_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
