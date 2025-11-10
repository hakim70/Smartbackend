from pydantic import BaseModel, EmailStr


class SuperVsisorBaseModel(BaseModel):
        email: EmailStr
        fullName:str
        password: str
        cin:int
        phoneNumber: str | None
        actor:str
    
    




class CreateSupervisorRequest(SuperVsisorBaseModel):
    pass
    
    
    

class UpdateSupervisorRequest(SuperVsisorBaseModel):
    pass
    
   
    
        
    
    