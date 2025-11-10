from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from shared.model.notification.notification import Notification





class NotificationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def create(self, notification: Notification):
        self.db.add(notification)
        await self.db.commit()
        await self.db.refresh(notification)
        return notification


    async def get_all(self):
        result = await self.db.execute(select(Notification))
        return result.scalars().all()
