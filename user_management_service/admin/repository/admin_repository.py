from shared.model.admin.admin import Admin
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession


class AdminRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def getById(self, id: int) -> Admin | None:
        result = await self.db.execute(select(Admin).filter(Admin.id == id))
        return result.scalars().first()
    

    async def create(self, admin: Admin) -> Admin:
        self.db.add(admin)
        await self.db.commit()
        await self.db.refresh(admin)
        return admin


    async def getByEmail(self, email: str) -> Admin | None:
        result = await self.db.execute(select(Admin).filter(Admin.email == email))
        return result.scalars().first()
