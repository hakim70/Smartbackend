from pydantic import BaseModel, EmailStr



class AgentBase(BaseModel):
    email: EmailStr
    password: str
    fullName: str
    cin:int
    phoneNumber: str | None
    sector_id: int
    




class CreateAgentRequest(AgentBase):
      actor:str
    
    
    
    

class UpdateAgentRequest(AgentBase):
      actor:str
    
   
    
        
    
   