from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from shared.database.users_db import get_users_db
from sector.repository.sector_repository import SectorRepository
from sector.service.sector_service import SectorService
from sector.dto.sector_request import CreateSectorRequest, UpdateSectorRequest
from sector.dto.sector_response import SectorResponse
from sqlalchemy.ext.asyncio import AsyncSession



sector_router = APIRouter(prefix="/sector", tags=["sector"])





def get_sector_service(db: AsyncSession= Depends(get_users_db)):
    repository = SectorRepository(db)
    return SectorService(repository, db)




@sector_router.post("/create", response_model=SectorResponse, status_code=status.HTTP_201_CREATED)
async def create_sector(request: CreateSectorRequest, service: SectorService = Depends(get_sector_service)):
    return await service.create_sector(request)




@sector_router.put("/update/{sector_id}", response_model=SectorResponse, status_code=status.HTTP_200_OK)
async def update_sector(sector_id: int, request: UpdateSectorRequest, service: SectorService = Depends(get_sector_service)):
    return await service.update_sector(sector_id, request)




@sector_router.delete("/delete/{sector_id}/actor/{actor}", status_code=status.HTTP_200_OK)
async def delete_sector(sector_id: int,actor:str, service: SectorService = Depends(get_sector_service)):
    await service.delete_sector(sector_id=sector_id,actor=actor)
    return {"message": "Sector deleted successfully"}



@sector_router.get("/get/{sector_id}", response_model=SectorResponse, status_code=status.HTTP_200_OK)
async def get_sector_(sector_id: int, service: SectorService = Depends(get_sector_service)):
    return await service.get_sector_by_id (sector_id)



@sector_router.get("/get_all", response_model=list[SectorResponse], status_code=status.HTTP_200_OK)
async def get_all_sectors(service: SectorService = Depends(get_sector_service)):
    return await service.get_all_sectors()


@sector_router.get("/get_sector_name/{sector_id}", response_model=str, status_code=status.HTTP_200_OK)
async def get_sector_name(sector_id: int, service: SectorService = Depends(get_sector_service)):
    return await service.get_sector_name_by_id(sector_id)
