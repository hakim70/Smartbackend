from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from shared.model.camera.camera import Camera



class CameraRepository:
    def __init__(self, db: AsyncSession):
        self.db = db



    async def create(self, camera: Camera):
        self.db.add(camera)
        await self.db.commit()
        await self.db.refresh(camera)
        return camera



    async def get_by_id(self, camera_id: int):
        result = await self.db.execute(select(Camera).filter(Camera.id == camera_id))
        return result.scalar_one_or_none()



    async def get_all(self):
        result = await self.db.execute(select(Camera))
        return result.scalars().all()



    async def delete(self, camera: Camera):
        await self.db.delete(camera)
        await self.db.commit()



    async def update(self, camera: Camera):
        await self.db.commit()
        await self.db.refresh(camera)
        return camera



    async def exists_by_url(self, url: str):
        result = await self.db.execute(select(Camera).filter(Camera.url == url))
        return result.scalar_one_or_none() is not None



    async def exists_by_referance(self, referance: str):
        result = await self.db.execute(select(Camera).filter(Camera.referance == referance))
        return result.scalar_one_or_none() is not None



    async def get_camera_name_by_referance(self, referance: str):
        result = await self.db.execute(select(Camera).filter(Camera.referance == referance))
        camera = result.scalar_one_or_none()
        return camera.name if camera else None
