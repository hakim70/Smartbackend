from fastapi import HTTPException
from camera.dto.camera_request import CreateCameraRequest, UpdateCameraRequest

from shared.model.log.log_request import LogRequest
from shared.shared_service.log_service.log_service import SharedService
from shared.model.camera.camera import Camera
from shared.model.sector.sector import Sector
from sector.repository.sector_repository import SectorRepository


class CameraService:
    def __init__(self, repository, db_session):
        self.repository = repository
        self.db = db_session
        self.sector_repository = SectorRepository(self.db)
        self.sharedService = SharedService(self.db)





    async def create_camera(self, request: CreateCameraRequest):
        if await self.repository.exists_by_url(request.url):
            raise HTTPException(status_code=409, detail="Camera already exists with this URL.")

        if await self.repository.exists_by_referance(request.referance):
            raise HTTPException(status_code=409, detail="Camera already exists with this reference.")

        sector = await self.sector_repository.get_by_id(request.sector_id)

        if not sector:
            raise HTTPException(status_code=400, detail="Sector not found.")

        new_camera = Camera(
            url=request.url,
            referance=request.referance,
            model=request.model,
            sector_id=request.sector_id,
        )
        await self.sharedService.CreateLog(
            request=LogRequest.create_log_request(actor=request.actor, target_type="CAMERA", target=request.referance)
        )

        return await self.repository.create(new_camera)







    async def get_camera(self, camera_id: int):
        camera = await self.repository.get_by_id(camera_id)
        if not camera:
            raise HTTPException(status_code=404, detail="Camera not found.")
        return camera






    async def get_all_cameras(self):
        cameras = await self.repository.get_all()
        
        for  i in range(20):
            print(cameras)
    
        return cameras


    async def update_camera(self, camera_id: int, request: UpdateCameraRequest):
        camera = await self.repository.get_by_id(camera_id)

        if not camera:
            raise HTTPException(status_code=404, detail="Camera not found.")

        sector = await self.sector_repository.get_by_id(request.sector_id)

        if not sector:
            raise HTTPException(status_code=400, detail="Sector not found.")

        await self.sharedService.UpdateLog(
            request=LogRequest.update_log_request(actor=request.actor, target_type="CAMERA", target=request.referance)
        )

        camera.url = request.url
        camera.referance = request.referance
        camera.model = request.model
        camera.sector_id = request.sector_id

        return await self.repository.update(camera)





    async def delete_camera(self, camera_id: int, actor: str):
        camera = await self.repository.get_by_id(camera_id)
        if not camera:
            raise HTTPException(status_code=404, detail="Camera not found.")

        await self.sharedService.DeleteLog(
            request=LogRequest.delete_log_request(actor=actor, target_type="CAMERA", target=camera.referance)
        )

        await self.repository.delete(camera)




    async def get_camera_name_by_referance(self, referance: str):
        camera = await self.repository.get_camera_name_by_referance(referance)
        if not camera:
            raise HTTPException(status_code=404, detail="Camera not found.")
        return camera
