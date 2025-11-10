from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from shared.model.user.user import User
from shared.model.supervisor.supervisor import Supervisor



class SupervisorRepository:
    def __init__(self, db: AsyncSession):
        self.db = db



    async def create(self, supervisor: Supervisor):
        self.db.add(supervisor)
        await self.db.commit()
        await self.db.refresh(supervisor)
        return supervisor



    async def get_by_id(self, supervisor_id: int):
        result = await self.db.execute(select(Supervisor).filter(Supervisor.id == supervisor_id))
        return result.scalar_one_or_none()



    async def get_all(self):
        result = await self.db.execute(select(Supervisor))
        return result.scalars().all()



    async def update(self, supervisor: Supervisor):
        await self.db.commit()
        await self.db.refresh(supervisor)
        return supervisor



    async def delete(self, supervisor: Supervisor):
        await self.db.delete(supervisor)
        await self.db.commit()



    async def exists_by_email(self, email: str):
        result = await self.db.execute(select(User).filter_by(email=email))
        return result.scalar_one_or_none() is not None



    async def exists_by_cin(self, cin: str):
        result = await self.db.execute(select(User).filter_by(cin=cin))
        return result.scalar_one_or_none() is not None



    async def exists_by_phone_number(self, phoneNumber: str):
        result = await self.db.execute(select(User).filter_by(phoneNumber=phoneNumber))
        return result.scalar_one_or_none() is not None



    async def get_nbr_supervisors(self):
        result = await self.db.execute(select(Supervisor))
        return len(result.scalars().all())
