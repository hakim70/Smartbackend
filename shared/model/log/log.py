import datetime
from sqlalchemy import Column,  DateTime, Integer, String
from datetime import datetime
from shared.database.users_db import Base





class Log(Base):
    __tablename__="log"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    actor= Column(String,nullable=False)
    target= Column(String,nullable=False)
    action = Column(String,nullable=False)
    target_type = Column(String,nullable=False)
    date = Column(DateTime, nullable=False, default=datetime.now)
    
    
   