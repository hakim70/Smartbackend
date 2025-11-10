from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from shared.model.user.user import User
from shared.model.agent.agent import Agent


class AgentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db




    async def create(self, agent: Agent):
        self.db.add(agent)
        await self.db.commit()
        await self.db.refresh(agent)
        return agent




    async def get_by_id(self, agent_id: int):
        result = await self.db.execute(select(Agent).filter(Agent.id == agent_id))
        return result.scalar_one_or_none()




    async def get_all(self):
        result = await self.db.execute(select(Agent))
        return result.scalars().all()





    async def update(self, agent: Agent):
        self.db.add(agent)
        await self.db.commit()
        await self.db.refresh(agent)
        return agent




    async def delete(self, agent: Agent):
        await self.db.delete(agent)
        await self.db.commit()




    async def exists_by_email(self, email: str):
        result = await self.db.execute(select(User).filter(User.email == email))
        return result.scalar_one_or_none() is not None




    async def exists_by_cin(self, cin: str):
        result = await self.db.execute(select(User).filter(User.cin == cin))
        return result.scalar_one_or_none() is not None




    async def exists_by_phone_number(self, phone_number: str):
        result = await self.db.execute(select(User).filter(User.phoneNumber == phone_number))
        return result.scalar_one_or_none() is not None




    async def get_not_active_agents(self):
        result = await self.db.execute(select(Agent).filter(Agent.isActive == False))
        return result.scalars().all()




    async def is_active(self, id: int):
        result = await self.db.execute(select(Agent).filter(Agent.id == id))
        agent = result.scalar_one_or_none()
        if agent:
            return agent.isActive
        return False


    async def get_nbr_agents(self):
        result = await self.db.execute(select(func.count(Agent.id)))
        return result.scalar_one()
