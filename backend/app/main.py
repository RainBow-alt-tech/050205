from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from app.core.config import settings
from app.core.database import init_db
from app.core.redis import init_redis, close_redis
from app.routers import auth, users, destinations, strategies, comments, social, travel_tools, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await init_redis()
    yield
    await close_redis()


app = FastAPI(
    title="旅游攻略平台 API",
    description="基于 FastAPI 开发的旅游攻略平台后端 API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), settings.UPLOAD_DIR)
os.makedirs(upload_dir, exist_ok=True)
app.mount(f"/{settings.UPLOAD_DIR}", StaticFiles(directory=upload_dir), name="uploads")

app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(destinations.router, prefix="/api")
app.include_router(strategies.router, prefix="/api")
app.include_router(comments.router, prefix="/api")
app.include_router(social.router, prefix="/api")
app.include_router(travel_tools.router, prefix="/api")
app.include_router(admin.router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "旅游攻略平台 API 运行中", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
