from shared.model.role.role import Role
from shared.model.role.role_names import RoleName
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from role.repository import role_repository



class RoleService:
    def __init__(self, role_repository: role_repository.RoleRepository):
        self.role_repository = role_repository
        
        
        
    @staticmethod

    async def init_roles(db: AsyncSession):
        for role_name in RoleName:
            result = await db.execute(select(Role).filter_by(name=role_name.value))
            existing_role = result.scalars().first()
            if not existing_role:
                new_role = Role(name=role_name.value)
                await role_repository.RoleRepository(db).create(new_role=new_role)  # <-- make sure this is awaited
                print(f"Role {role_name.value} created.")

            
            
            
            