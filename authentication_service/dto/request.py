from pydantic import BaseModel, EmailStr




class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    phoneNumber: str= None







class LoginRequest(BaseModel):
    email: EmailStr
    password: str
