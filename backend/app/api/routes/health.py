from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from backend.app.db.mongo import get_database

router = APIRouter()


@router.get("/health")
def health_check():
    try:
        get_database().command("ping")
        return {
            "status": "ok",
            "database": "connected"
        }
    except PyMongoError:
        return JSONResponse(
            status_code=503,
            content={
                "status": "degraded",
                "database": "unavailable"
            }
        )
