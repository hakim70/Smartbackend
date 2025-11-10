from sqlalchemy.ext.asyncio import AsyncSession
from shared.model.role.role_names import RoleName
from shared.model.admin.admin import Admin
from supervisor.repository.supervisor_repository import SupervisorRepository
from agent.repository.agent_repository import AgentRepository
from sector.repository.sector_repository import SectorRepository
from role.repository.role_repository import RoleRepository
from admin.repository.admin_repository import AdminRepository
from utils.utils import hash_password


class AdminService:
    def __init__(self, role_repository: RoleRepository):
        self.role_repository = role_repository
    
    
    async def get_nbr_supervisors(self, supervisorRepository: SupervisorRepository):
        return await supervisorRepository.get_nbr_supervisors()
    
    
    async def get_nbr_sectors(self, sectorRepository: SectorRepository):
        return await sectorRepository.get_nbr_sectors()
    

    async def get_nbr_agents(self, agentRepository: AgentRepository):
        return await agentRepository.get_nbr_agents()
    
    
    async def create_admin_if_not_exists(self, adminRepository: AdminRepository, db: AsyncSession):
        role = await self.role_repository.getRoleByRoleName(roleName=RoleName.ADMIN.value)
        
        admin_exists = await adminRepository.getByEmail("admin@gmail.com")
        if not admin_exists:
            admin = Admin(
                email="admin@gmail.com",
                fullName="admin",
                type=RoleName.ADMIN.value,
                password=hash_password("admin"),
                phoneNumber="+216123456",
                cin=12345,
                role_id=role.id,
            )
            await adminRepository.create(admin)
