from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database.users_db import get_users_db
from log_service.log_service import SharedService




log_router = APIRouter(prefix="/log", tags=["log"])


@log_router.get("/getAll")
async def get_all_logs(db: AsyncSession = Depends(get_users_db)):
    service = SharedService(db)
    logs = await service.getLogs()
    return logs
