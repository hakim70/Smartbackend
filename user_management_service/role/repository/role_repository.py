from sqlalchemy.future import select
from shared.model.role.role import Role
from sqlalchemy.ext.asyncio import AsyncSession


class RoleRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def getRoleByRoleName(self, roleName: str) -> Role | None:
        result = await self.db.execute(select(Role).filter(Role.name == roleName))
        return result.scalars().first()
    

    async def create(self, new_role: Role) -> Role:
        self.db.add(new_role)
        await self.db.commit()
        await self.db.refresh(new_role)
        return new_role
