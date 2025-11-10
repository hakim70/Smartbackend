from sqlalchemy import Column, ForeignKey, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from shared.database.users_db import Base

from shared.model.supervisor.supervisor import Supervisor


class EmailReceiver(Base):
    __tablename__ = "email_receivers"
    
    id = Column(Integer, primary_key=True)
    supervisor_id = Column(Integer, ForeignKey("supervisor.id"), nullable=True)  # Changed to nullable
    sector_id = Column(Integer, ForeignKey("sector.id"), nullable=True)
    supervisor = relationship("Supervisor", back_populates="email_receivers")
    sector = relationship("Sector", back_populates="email_receivers")
    
    email = Column(String, nullable=False, unique=True)
    full_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    actor = Column(String, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<EmailReceiver(id={self.id}, email='{self.email}', supervisor_id={self.supervisor_id})>"