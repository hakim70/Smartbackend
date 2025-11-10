from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from shared.model.sector.sector import Sector



class SectorRepository:
    def __init__(self, db: AsyncSession):
        self.db = db



    async def create(self, sector: Sector):
        self.db.add(sector)
        await self.db.commit()
        await self.db.refresh(sector)
        return sector



    async def get_by_id(self, sector_id: int):
        result = await self.db.execute(select(Sector).filter(Sector.id == sector_id))
        return result.scalar_one_or_none()



    async def get_all(self):
        result = await self.db.execute(select(Sector))
        return result.scalars().all()



    async def update(self, sector: Sector):
        await self.db.commit()
        await self.db.refresh(sector)
        return sector



    async def delete(self, sector: Sector):
        await self.db.delete(sector)
        await self.db.commit()



    async def exists_by_name(self, name: str):
        result = await self.db.execute(select(Sector).filter(Sector.name == name))
        return result.scalar_one_or_none() is not None



    async def get_nbr_sectors(self):
        result = await self.db.execute(select(Sector))
        return len(result.scalars().all())



    async def get_sector_name_by_id(self, sector_id: int):
        result = await self.db.execute(select(Sector).filter(Sector.id == sector_id))
        sector = result.scalar_one_or_none()
        return sector.name if sector else None
