    
from sqlalchemy import Column, ForeignKey, Integer, String,Boolean
from sqlalchemy.orm import relationship
from shared.database.users_db import Base





class Camera(Base):
    __tablename__ ="camera"
    
    id= Column(Integer,primary_key=True,autoincrement=True)
    referance=Column(String,unique=True)
    url = Column(String,unique=True)
    model = Column(String)
    activated= Column(Boolean,default=False)
    
    
    sector_id = Column(Integer, ForeignKey("sector.id"))
    sector = relationship("Sector", back_populates="cameras")
    
    notifications = relationship("Notification", back_populates="camera")