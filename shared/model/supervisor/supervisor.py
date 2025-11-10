from sqlalchemy import Column, ForeignKey, Integer
from sqlalchemy.orm import relationship
from shared.model.user.user import User
from shared.database.users_db import Base

class Supervisor(User, Base):
    __tablename__ = "supervisor"
    
    id = Column(Integer, ForeignKey("user.id"), primary_key=True)
    email_receivers = relationship("EmailReceiver", back_populates="supervisor", cascade="all, delete-orphan")
    
    __mapper_args__ = {
        'polymorphic_identity': 'supervisor',
    }

    def __repr__(self):
        return f"<Supervisor(id={self.id}, receivers_count={len(self.email_receivers) if self.email_receivers else 0})>"