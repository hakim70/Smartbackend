import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List, Optional
from shared.model.email.emailreceiver import EmailReceiver
from sqlalchemy.exc import IntegrityError, OperationalError
from fastapi import HTTPException

logger = logging.getLogger(__name__)

class EmailReceiverRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, receiver: EmailReceiver) -> EmailReceiver:
        try:
            self.db.add(receiver)
            await self.db.commit()
            await self.db.refresh(receiver)
            logger.debug(f"Created EmailReceiver with id: {receiver.id}")
            return receiver
        except IntegrityError as e:
            logger.error(f"Integrity error creating EmailReceiver: {str(e)}")
            await self.db.rollback()
            raise HTTPException(status_code=409, detail=f"Database integrity error: {str(e.orig)}")
        except OperationalError as e:
            logger.error(f"Database operational error: {str(e)}")
            await self.db.rollback()
            raise HTTPException(status_code=500, detail="Database connection error")
        except Exception as e:
            logger.error(f"Unexpected error creating EmailReceiver: {str(e)}")
            await self.db.rollback()
            raise

    async def get_by_id(self, id: int) -> Optional[EmailReceiver]:
        result = await self.db.execute(
            select(EmailReceiver)
            .options(selectinload(EmailReceiver.supervisor), selectinload(EmailReceiver.sector))
            .filter(EmailReceiver.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> List[EmailReceiver]:
        result = await self.db.execute(
            select(EmailReceiver)
            .options(selectinload(EmailReceiver.supervisor), selectinload(EmailReceiver.sector))
            .order_by(EmailReceiver.created_at.desc())
        )
        return result.scalars().all()

    async def get_by_supervisor_id(self, supervisor_id: int) -> List[EmailReceiver]:
        result = await self.db.execute(
            select(EmailReceiver)
            .options(selectinload(EmailReceiver.supervisor), selectinload(EmailReceiver.sector))
            .filter(EmailReceiver.supervisor_id == supervisor_id)
            .order_by(EmailReceiver.created_at.desc())
        )
        return result.scalars().all()

    async def get_by_email_address(self, email: str) -> Optional[EmailReceiver]:
        result = await self.db.execute(
            select(EmailReceiver)
            .options(selectinload(EmailReceiver.supervisor), selectinload(EmailReceiver.sector))
            .filter(EmailReceiver.email == email)
        )
        return result.scalar_one_or_none()

    async def update(self, receiver: EmailReceiver) -> EmailReceiver:
        await self.db.commit()
        await self.db.refresh(receiver)
        return receiver

    async def delete(self, receiver: EmailReceiver):
        await self.db.delete(receiver)
        await self.db.commit()

    async def exists_by_email(self, email: str) -> bool:
        result = await self.db.execute(select(EmailReceiver).filter(EmailReceiver.email == email))
        return result.scalar_one_or_none() is not None

    async def exists_by_supervisor_and_email(self, supervisor_id: int, email: str) -> bool:
        result = await self.db.execute(
            select(EmailReceiver).filter(
                EmailReceiver.supervisor_id == supervisor_id,
                EmailReceiver.email == email
            )
        )
        return result.scalar_one_or_none() is not None