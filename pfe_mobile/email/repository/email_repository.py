from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from shared.model.email.email import Email


class EmailRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, email: Email):
        self.db.add(email)
        await self.db.commit()
        await self.db.refresh(email)
        return email

    async def get_by_id(self, email_id: int):
        result = await self.db.execute(select(Email).filter(Email.id == email_id))
        return result.scalar_one_or_none()

    async def get_all(self):
        result = await self.db.execute(select(Email))
        return result.scalars().all()

    async def get_by_supervisor_id(self, supervisor_id: int):
        result = await self.db.execute(select(Email).filter(Email.supervisor_id == supervisor_id))
        return result.scalars().all()

    async def get_by_email_address(self, email_address: str):
        result = await self.db.execute(select(Email).filter(Email.email == email_address))
        return result.scalar_one_or_none()

    async def delete(self, email: Email):
        await self.db.delete(email)
        await self.db.commit()

    async def update(self, email: Email):
        await self.db.commit()
        await self.db.refresh(email)
        return email

    async def exists_by_email(self, email_address: str):
        result = await self.db.execute(select(Email).filter(Email.email == email_address))
        return result.scalar_one_or_none() is not None

    async def exists_by_supervisor_and_email(self, supervisor_id: int, email_address: str):
        result = await self.db.execute(
            select(Email).filter(
                Email.supervisor_id == supervisor_id,
                Email.email == email_address
            )
        )
        return result.scalar_one_or_none() is not None