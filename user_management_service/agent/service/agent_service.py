from fastapi import HTTPException
from agent.dto.agent_request import CreateAgentRequest, UpdateAgentRequest
from shared.model.role.role_names import RoleName
from shared.model.agent.agent import Agent
from shared.shared_service.log_service.log_service import SharedService
from shared.model.log.log_request import LogRequest

from sector.repository.sector_repository import SectorRepository
from utils.emailConfig.emailConfig import send_email
from utils.utils import hash_password











passwords = {}





class AgentService:
    def __init__(self, repository, role_repository, db_session):
        self.db = db_session
        self.role_repository = role_repository
        self.repository = repository
        self.sector_repository = SectorRepository(self.db)
        self.sharedService = SharedService(self.db)
        
        
        

    async def create_agent(self, request: CreateAgentRequest):
        role = await self.role_repository.getRoleByRoleName(roleName=RoleName.AGENT.value)
        camera = await self.sector_repository.get_by_id(request.sector_id)

        if await self.repository.exists_by_email(request.email):
            raise HTTPException(status_code=409, detail="Agent already exists with this email.")

        if await self.repository.exists_by_cin(request.cin):
            raise HTTPException(status_code=409, detail="Agent already exists with this CIN.")

        if await self.repository.exists_by_phone_number(request.phoneNumber):
            raise HTTPException(status_code=409, detail="Agent already exists with this phone number.")

        if not camera:
            raise HTTPException(status_code=404, detail="Sector not found.")
        


        new_agent = Agent(
            fullName=request.fullName,
            email=request.email,
            phoneNumber=request.phoneNumber,
            sector_id=request.sector_id,
            password=hash_password(request.password),
            cin=request.cin,
            type=RoleName.AGENT.value,
            role_id=role.id,
        )

        passwords[request.email] = request.password

        await self.sharedService.CreateLog(
            request=LogRequest.create_log_request(actor=request.actor, target_type="AGENT", target=request.email)
        )

        return await self.repository.create(new_agent)









    async def update_agent(self, agent_id: int, request: UpdateAgentRequest):
        
        
        
        agent = await self.repository.get_by_id(agent_id)
        sector = await self.sector_repository.get_by_id(request.sector_id)




        if not sector:
            raise HTTPException(status_code=404, detail="Sector not found.")

        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found.")

        if await self.repository.exists_by_email(request.email) and agent.email != request.email:
            raise HTTPException(status_code=409, detail="Agent already exists with this email.")

        if await self.repository.exists_by_cin(request.cin) and agent.cin != request.cin:
            raise HTTPException(status_code=409, detail="Agent already exists with this CIN.")

        if await self.repository.exists_by_phone_number(request.phoneNumber) and agent.phoneNumber != request.phoneNumber:
            raise HTTPException(status_code=409, detail="Agent already exists with this phone number.")




        agent.email = request.email
        if request.password:
            agent.password = hash_password(request.password)
            
            
        agent.cin = request.cin
        agent.fullName = request.fullName
        agent.phoneNumber = request.phoneNumber



        await self.sharedService.UpdateLog(
            request=LogRequest.update_log_request(actor=request.actor, target_type="AGENT", target=agent.email)
        )
        
        

        return await self.repository.update(agent)







    async def delete_agent(self, agent_id: int, actor: str):
        agent = await self.repository.get_by_id(agent_id)
        
        
        
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found.")

        await self.sharedService.DeleteLog(
            request=LogRequest.delete_log_request(actor=actor, target_type="agent", target=agent.email)
        )

        await self.repository.delete(agent)
        
        
        
        

    async def get_agent(self, agent_id: int):
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found.")
        return agent
    
    
    
    
    

    async def get_all_agents(self):
        agents = await self.repository.get_all()
        if not agents:
            raise HTTPException(status_code=404, detail="No agents found.")
        return agents




    async def activate_agent(self, agent_id: int):
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found.")

        password = passwords.get(agent.email)
        if not password:
            raise HTTPException(status_code=500, detail="Password not found.")

        agent.isActive = True

        send_email(
            to=agent.email,
            subject="WELCOME TO OUR TEAM AGENT " + agent.fullName,
            content=f"HELLO {agent.fullName}\n WELCOME TO OUR TEAM SIR, WE ARE HAPPY TO HAVE YOU WITH US.\n YOUR PASSWORD IS: {password}"
        )


        del passwords[agent.email]


        return await self.repository.update(agent)








    async def get_not_active_agents(self):
        
        
        agents = await self.repository.get_not_active_agents()
        if not agents:
            raise HTTPException(status_code=404, detail="No not active agents found.")
        return agents







    async def is_agent_active(self, agent_id: int):
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found.")

        return await self.repository.is_active(agent_id)
