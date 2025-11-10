
from sqlalchemy import Column, ForeignKey, Integer, String,Boolean
from sqlalchemy.orm import relationship
from shared.database.users_db import Base
# so sql alchemy can see the Role class
from shared.model.role.role import Role






class User(Base):
    __tablename__ ="user"
        
    id= Column(Integer,primary_key=True,autoincrement=True)
    fullName= Column(String,nullable=False)
    email = Column(String,unique=True,nullable=False)
    password= Column(String,default=False)
    cin= Column(Integer,unique=True)
    phoneNumber= Column(String,unique=True)
    isActive= Column(Boolean,default=False)
        
    role_id =Column(Integer,ForeignKey("role.id"))
    role = relationship("Role", back_populates="users")
    

    
    type=Column(String,nullable=False)
    
    
    __mapper_args = {
        'polymorphic_identity': 'user',
        'polymorphic_on': type
    }

        
        