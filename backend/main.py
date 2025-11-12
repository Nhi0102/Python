from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.db.config import PROJECT_ROOT
from pathlib import Path

# Core infrastructure
from backend.core.config import settings
from backend.core.logger import setup_logging, get_logger
from backend.core.exceptions import setup_exception_handlers

from backend.db import Database

from backend.app.api.auth_routes import router as auth_router
from backend.app.api.face_routes import router as face_router
from backend.app.api.health_routes import router as health_router

# Setup logging
setup_logging(
    log_level=settings.logs.level,
    log_format=settings.logs.format
)
logger = get_logger(__name__)

# Khởi tạo FastAPI app
app = FastAPI(
    title=settings.api.title,
    version=settings.api.version,
    description=settings.api.description,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ⚠️ Cho phép tất cả origin trong dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware gắn request_id
@app.middleware("http")
async def add_request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", f"req-{id(request)}")
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response

# Exception handlers
setup_exception_handlers(app)

# Mount uploads folder as static so frontend can fetch images via URL
try:
    upload_dir = PROJECT_ROOT / Path(str(settings.files.upload_dir))
    app.mount("/uploads", StaticFiles(directory=str(upload_dir)), name="uploads")
    logger.info(f"✅ Mounted uploads static: /uploads -> {upload_dir}")
except Exception as e:
    logger.warning(f"Could not mount uploads static: {e}")

# Kết nối DB
db = Database()

# Đăng ký router
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(face_router)

# Route test
@app.get("/test")
async def test():
    return {"message": "Test route works"}

@app.post("/test-post")
async def test_post():
    return {"message": "Test POST works"}

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 API Server starting up...")
    try:
        db.connect()
        logger.info("✅ Database connected successfully")
        print("=" * 70)
        print(f"🎯 API Server đã khởi động thành công tại http://{settings.api.host}:{settings.api.port}")
        print("=" * 70)
    except Exception as e:
        logger.error(f"❌ Startup failed: {str(e)}", exc_info=True)
        raise

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("🛑 API Server shutting down...")
    try:
        db.disconnect()
        logger.info("✅ Database disconnected")
    except Exception as e:
        logger.error(f"Error during shutdown: {str(e)}", exc_info=True)

@app.get("/")
async def root():
    return {
        "message": "Attendance System API - Running ✅",
        "version": settings.api.version,
        "environment": settings.environment,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.api.host,
        port=settings.api.port,
        reload=True
    )
