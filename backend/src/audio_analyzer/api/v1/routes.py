from fastapi import APIRouter

router = APIRouter()
from .endpoints import health, analyse, fix, storage  # noqa: E402,F401

router.include_router(health.router, prefix="/health", tags=["health"])
router.include_router(analyse.router, prefix="/analyze", tags=["analyze"])
router.include_router(fix.router, prefix="/fix", tags=["fix"])
router.include_router(storage.router, prefix="", tags=["storage"])