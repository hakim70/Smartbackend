from fastapi import HTTPException
from shared.model.log.log_request import LogRequest
from sector.dto.sector_request import CreateSectorRequest, UpdateSectorRequest
from shared.shared_service.log_service.log_service import SharedService
from shared.model.sector.sector import Sector


class SectorService:
    def __init__(self, repository, db_session):
        self.db = db_session
        self.repository = repository
        self.sharedService = SharedService(self.db)


    async def create_sector(self, request: CreateSectorRequest):
        if await self.repository.exists_by_name(request.name):
            raise HTTPException(status_code=409, detail="Sector already exists.")

        new_sector = Sector(
            name=request.name,
            description=request.description,
        )

        await self.sharedService.CreateLog(
            request=LogRequest.create_log_request(actor=request.actor, target_type="SECTOR", target=request.name)
        )

        return await self.repository.create(new_sector)


    async def update_sector(self, sector_id: int, request: UpdateSectorRequest):
        sector = await self.repository.get_by_id(sector_id)
        if not sector:
            raise HTTPException(status_code=404, detail="Sector not found.")

        if await self.repository.exists_by_name(request.name):
            raise HTTPException(status_code=409, detail="Sector already exists.")

        await self.sharedService.UpdateLog(
            request=LogRequest.update_log_request(actor=request.actor, target_type="SECTOR", target=request.name)
        )

        sector.name = request.name
        sector.description = request.description

        return await self.repository.update(sector)


    async def delete_sector(self, sector_id: int, actor: str):
        sector = await self.repository.get_by_id(sector_id)
        if not sector:
            raise HTTPException(status_code=404, detail="Sector not found.")

        await self.sharedService.DeleteLog(
            request=LogRequest.delete_log_request(actor=actor, target_type="SECTOR", target=sector.name)
        )

        await self.repository.delete(sector)


    async def get_sector_by_id(self, sector_id: int):
        sector = await self.repository.get_by_id(sector_id)
        if not sector:
            raise HTTPException(status_code=404, detail="Sector not found.")

        return sector


    async def get_all_sectors(self):
        sectors = await self.repository.get_all()
        if not sectors:
            raise HTTPException(status_code=404, detail="No sectors found.")

        return sectors


    async def get_sector_name_by_id(self, sector_id: int):
        sector = await self.repository.get_sector_name_by_id(sector_id)
        if not sector:
            raise HTTPException(status_code=404, detail="Sector not found.")

        return sector
