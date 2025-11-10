import traceback
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from shared.database.users_db import get_users_db
from camera.repository.camera_repository import CameraRepository
from camera.service.camera_service import CameraService
from camera.dto.camera_request import CreateCameraRequest, UpdateCameraRequest
from camera.dto.camera_response import CameraResponse
from sqlalchemy.ext.asyncio import AsyncSession



camera_router = APIRouter(prefix="/camera", tags=["camera"])




def get_camera_service(db: AsyncSession = Depends(get_users_db)):
    repository = CameraRepository(db)
    return CameraService(repository, db)




@camera_router.post("/create", response_model=CameraResponse, status_code=status.HTTP_201_CREATED)
async def create_camera(request: CreateCameraRequest, service: CameraService = Depends(get_camera_service)):
    return await service.create_camera(request)




@camera_router.get("/get/{camera_id}", response_model=CameraResponse, status_code=status.HTTP_200_OK)
async def get_camera(camera_id: int, service: CameraService = Depends(get_camera_service)):
    return await service.get_camera(camera_id)




@camera_router.get("/get_all", response_model=list[CameraResponse], status_code=status.HTTP_200_OK)
async def get_all_cameras(service: CameraService = Depends(get_camera_service)):
    try:
        return await service.get_all_cameras()
    except Exception as e:
        print("Route error:", e)
        traceback.print_exc()  # 🔥 This will print the full stack trace
        raise





@camera_router.put("/update/{camera_id}", response_model=CameraResponse, status_code=status.HTTP_200_OK)
async def update_camera(camera_id: int, request: UpdateCameraRequest, service: CameraService = Depends(get_camera_service)):
    return await service.update_camera(camera_id, request)




@camera_router.delete("/delete/{camera_id}/actor/{actor}", status_code=status.HTTP_200_OK)
async def delete_camera(camera_id: int,actor:str, service: CameraService = Depends(get_camera_service)):
    await service.delete_camera(camera_id=camera_id, actor=actor)
    return {"message": "Camera deleted successfully"}




@camera_router.get("/get_camera_name/{referance}", response_model=str, status_code=status.HTTP_200_OK)
async def get_camera_name(referance: str, service: CameraService = Depends(get_camera_service)):
    return await service.get_camera_name_by_referance(referance)