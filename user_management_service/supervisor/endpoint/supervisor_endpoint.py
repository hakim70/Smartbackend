from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from shared.database.users_db import get_users_db
from supervisor.dto.supervisor_request import CreateSupervisorRequest

from supervisor.dto.supervisor_response import SupervisorResponse
from supervisor.repository.supervisor_repository import SupervisorRepository

from supervisor.service.supervisor_service import SupervisorService
from role.repository.role_repository import RoleRepository

from sqlalchemy.ext.asyncio import AsyncSession




supervisor_router = APIRouter(
    prefix="/supervisor",
    tags=["supervisor"],

)



# Inject the supervisor service
def get_supervisor_service(db: AsyncSession = Depends(get_users_db)):
    supervisor_repository = SupervisorRepository(db)
    role_repository = RoleRepository(db)
    return SupervisorService(supervisor_repository,role_repository, db)





# CREATE
@supervisor_router.post("/create", response_model=SupervisorResponse, status_code=201)
async def create_supervisor(
    request: CreateSupervisorRequest, 
    supervisor_service: SupervisorService = Depends(get_supervisor_service)
):
    return await supervisor_service.create_supervisor(request)





# GET ONE
@supervisor_router.get("/get/{supervisor_id}", response_model=SupervisorResponse, status_code=200)
async def get_supervisor(
    supervisor_id: int, 
    supervisor_service: SupervisorService = Depends(get_supervisor_service)
):
    return await supervisor_service.get_supervisor(supervisor_id)





# GET ALL
@supervisor_router.get("/get_all", response_model=list[SupervisorResponse], status_code=200)
async def get_all_supervisors(
    supervisor_service: SupervisorService = Depends(get_supervisor_service)
):
    return await supervisor_service.get_all_supervisors()





# UPDATE
@supervisor_router.put("/update/{supervisor_id}", response_model=SupervisorResponse, status_code=200)
async def update_supervisor(
    supervisor_id: int, 
    request: CreateSupervisorRequest, 
    supervisor_service: SupervisorService = Depends(get_supervisor_service)
):
    return await supervisor_service.update_supervisor(supervisor_id, request)





# DELETE
@supervisor_router.delete("/delete/{supervisor_id}/actor/{actor}", status_code=200)
async def delete_supervisor(
    supervisor_id: int, 
    actor: str,
    supervisor_service: SupervisorService = Depends(get_supervisor_service)
):
   await supervisor_service.delete_supervisor(supervisor_id=supervisor_id, actor=actor)
 
