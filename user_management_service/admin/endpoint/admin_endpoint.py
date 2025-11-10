from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from supervisor.repository.supervisor_repository import SupervisorRepository
from sector.repository.sector_repository import SectorRepository
from agent.repository.agent_repository import AgentRepository
from role.repository.role_repository import RoleRepository
from admin.repository.admin_repository import AdminRepository
from admin.service.admin_service import AdminService
from shared.database.users_db import get_users_db




admin_router = APIRouter(prefix="/admin", tags=["admin"])





@admin_router.get("/nbr_supervisors")
async def get_nbr_supervisors(
    db: AsyncSession = Depends(get_users_db),
):
    supervisor_repo = SupervisorRepository(db)
    role_repo = RoleRepository(db)
    admin_service = AdminService(role_repo)
    
    nbr = await admin_service.get_nbr_supervisors(supervisor_repo)
    if nbr is None or nbr == 0:
        raise HTTPException(status_code=404, detail="No supervisors found.")
    return {"number_of_supervisors": nbr}





@admin_router.get("/nbr_sectors")
async def get_nbr_sectors(
    db: AsyncSession = Depends(get_users_db),
):
    sector_repo = SectorRepository(db)
    role_repo = RoleRepository(db)
    admin_service = AdminService(role_repo)
    
    nbr = await admin_service.get_nbr_sectors(sector_repo)
    if nbr is None or nbr == 0:
        raise HTTPException(status_code=404, detail="No sectors found.")
    return {"number_of_sectors": nbr}


@admin_router.get("/nbr_agents")
async def get_nbr_agents(
    db: AsyncSession = Depends(get_users_db),
):
    agent_repo = AgentRepository(db)
    role_repo = RoleRepository(db)
    admin_service = AdminService(role_repo)
    
    nbr = await admin_service.get_nbr_agents(agent_repo)
    if nbr is None or nbr == 0:
        raise HTTPException(status_code=404, detail="No agents found.")
    return {"number_of_agents": nbr}
