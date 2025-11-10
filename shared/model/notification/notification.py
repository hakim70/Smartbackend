from sqlalchemy import Column, ForeignKey, Integer, String
from shared.database.users_db import Base
from sqlalchemy.orm import relationship
from shared.model.camera.camera import Camera
from shared.model.sector.sector import Sector








class Notification(Base):
    __tablename__ ="notification"
    
    id= Column(Integer,primary_key=True,autoincrement=True)
    
    frame_id = Column(Integer,nullable=False)
    
    image_path = Column(String,nullable=False)
    
    detection_time = Column(String,nullable=False)
    
    confidence = Column(String,nullable=False)
    
    label = Column(String,nullable=False)
    
    camera_reference = Column(String,nullable=False)
    
  
    

    camera_id = Column(Integer, ForeignKey("camera.id"))
    camera = relationship("Camera", back_populates="notifications")
    
    sector_id = Column(Integer, ForeignKey("sector.id"))
    sector = relationship("Sector", back_populates="notifications")