from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from shared.database.users_db import Base

from shared.model.agent.agent import Agent
from shared.model.email.emailreceiver import EmailReceiver

class Sector(Base):
    __tablename__ = "sector"
    
    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=False)
    
    agents = relationship("Agent", back_populates="sector")
    cameras = relationship("Camera", back_populates="sector")
    notifications = relationship("Notification", back_populates="sector")
    email_receivers = relationship("EmailReceiver", back_populates="sector")  # Relation avec EmailReceiver