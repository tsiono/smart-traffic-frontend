from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import get_db

router = APIRouter()


@router.get("/", summary="Health check (app + DB)")
def health_check(db=Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except SQLAlchemyError:
        db_status = "error"

    return {
        "status": "ok",
        "database": db_status,
    }
