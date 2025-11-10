from pydantic import BaseModel

class SupervisorResponse(BaseModel):
    id: int
    email: str
    fullName:str
    phoneNumber: str
    cin: int
    role_id: int

# RETURN AN SQL ALCHEMY OBJECT
    class Config:
        from_attributes = True
