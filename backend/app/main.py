from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
import os
import time
import logging
from app.core.config import settings
from app.core.database import init_db
from app.core.redis import init_redis, close_redis
from app.core.exceptions import (
    AppError,
    app_error_handler,
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler
)
from app.routers import auth, users, destinations, strategies, comments, social, travel_tools, admin

logger = logging.getLogger(__name__)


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


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "")
    
    logger.info(
        f"[REQUEST] {request.method} {request.url.path} | "
        f"IP: {client_ip} | "
        f"User-Agent: {user_agent[:100]}"
    )
    
    try:
        response = await call_next(request)
        process_time = (time.time() - start_time) * 1000
        
        logger.info(
            f"[RESPONSE] {request.method} {request.url.path} | "
            f"Status: {response.status_code} | "
            f"Duration: {process_time:.2f}ms"
        )
        
        return response
    except Exception as e:
        process_time = (time.time() - start_time) * 1000
        logger.error(
            f"[ERROR] {request.method} {request.url.path} | "
            f"Exception: {str(e)} | "
            f"Duration: {process_time:.2f}ms",
            exc_info=True
        )
        raise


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

app.add_exception_handler(AppError, app_error_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)


@app.get("/")
async def root():
    return {"message": "旅游攻略平台 API 运行中", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
