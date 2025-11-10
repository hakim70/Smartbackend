from sqlalchemy import Column, ForeignKey, Integer
from shared.model.user.user import User
from shared.database.users_db import Base







class Admin(User,Base):
    __tablename__="admin"
    
    id = Column(Integer,ForeignKey("user.id"), primary_key=True)
    
    
    
    __mapper_args = {
        'polymorphic_identity':'admin',
    }