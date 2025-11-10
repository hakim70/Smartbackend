
from sqlalchemy import Column, Integer, Enum
from sqlalchemy.orm import relationship
from shared.model.role.role_names import RoleName
from shared.database.users_db import Base






class Role(Base):
    __tablename__ ="role"
    id= Column(Integer,primary_key=True,autoincrement=True)
    name = Column(Enum(RoleName),unique=True,nullable=False)
    
    users = relationship("User", back_populates="role")
 
    
    
