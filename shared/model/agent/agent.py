from sqlalchemy import Column, ForeignKey, Integer
from shared.model.user.user import User
from sqlalchemy.orm import relationship
from shared.database.users_db import Base





class Agent(User,Base):
    __tablename__="agent"
    
    id = Column(Integer,ForeignKey("user.id"), primary_key=True)
    
      
    sector_id = Column(Integer, ForeignKey("sector.id"))
    
    sector = relationship("Sector", back_populates="agents")
    
    
    
    __mapper_args = {
        'polymorphic_identity':'agent',
    }


