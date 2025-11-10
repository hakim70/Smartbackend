from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from shared.database.users_db import get_users_db
from agent.service.agent_service import AgentService
from agent.repository.agent_repository import AgentRepository
from agent.dto.agent_request import CreateAgentRequest, UpdateAgentRequest
from agent.dto.agent_response import AgentResponse
from role.repository.role_repository import RoleRepository
from sqlalchemy.ext.asyncio import AsyncSession

agent_router = APIRouter(prefix="/agent", tags=["agent"])




def get_agent_service(db: AsyncSession = Depends(get_users_db)):
    repository = AgentRepository(db)
    role_repository = RoleRepository(db)
    return AgentService(repository,role_repository, db)





@agent_router.post("/create", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(request: CreateAgentRequest, service: AgentService = Depends(get_agent_service)):
    return await service.create_agent(request)





@agent_router.put("/update/{agent_id}", response_model=AgentResponse, status_code=status.HTTP_200_OK)
async def update_agent(agent_id: int, request: UpdateAgentRequest, service: AgentService = Depends(get_agent_service)):
    return await service.update_agent(agent_id, request)


@agent_router.patch("/activate/{agent_id}",response_model=AgentResponse, status_code=status.HTTP_200_OK)
async def activate_agent(agent_id: int, service: AgentService = Depends(get_agent_service)):
    return await service.activate_agent(agent_id)


@agent_router.delete("/delete/{agent_id}/actor/{actor}", status_code=status.HTTP_200_OK)
async def delete_agent(agent_id: int,actor:str, service: AgentService = Depends(get_agent_service)):
    await service.delete_agent(agent_id=agent_id, actor=actor)
    return {"message": "Agent deleted successfully"}




@agent_router.get("/get/{agent_id}", response_model=AgentResponse, status_code=status.HTTP_200_OK)
async def get_agent(agent_id: int, service: AgentService = Depends(get_agent_service)):
    return await service.get_agent(agent_id)




@agent_router.get("/get_all", response_model=list[AgentResponse], status_code=status.HTTP_200_OK)
async def get_all_agents(service: AgentService = Depends(get_agent_service)):
    return await service.get_all_agents()


@agent_router.get("/get_not_active", response_model=list[AgentResponse], status_code=status.HTTP_200_OK)
async def get_not_active_agents(service: AgentService = Depends(get_agent_service)):
    return await service.get_not_active_agents()


@agent_router.get("/is_active/{agent_id}", status_code=status.HTTP_200_OK)
async def is_agent_active(agent_id: int, service: AgentService = Depends(get_agent_service)):
    return await service.is_agent_active(agent_id)