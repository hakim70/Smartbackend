from datetime import timedelta
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import ValidationError
import uvicorn
from shared.model.log.log_request import LogRequest
from shared.shared_service.log_service.log_service import SharedService
from shared.model.role.role import Role
from shared.database.users_db import get_users_db
from dto.request import LoginRequest
from shared.model.user.user import User
from service.service import create_access_token, is_user_exists, get_password_hash
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




@app.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_users_db)):
    
    service = SharedService(db)
    
    try:
        login_request = LoginRequest(email=form_data.username, password=form_data.password)
    except ValidationError:
        raise HTTPException(status_code=400, detail="Invalid email format")

    user = await is_user_exists(login_request, db)

    if not user:
        raise HTTPException(status_code=400, detail="Invalid credentials")

    # Async query for role
    result = await db.execute(select(Role).where(Role.id == user.role_id))
    role = result.scalars().first()

    access_token = create_access_token(
        data={"sub": user.email,"id":user.id, "role": role.name.value, "isActive": user.isActive},
        expires_delta=timedelta(minutes=30)
    )
    
    await service.DeleteLog(
            request=LogRequest.login_log_request(actor=login_request.email, target_type="AUTHENTICATION", target="APP")
        )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/health")
async def status():
    return {"message": "Authenticator is up and running"}



if __name__ == "__main__":
    uvicorn.run("authenticator:app", host="0.0.0.0", port=8005, reload=True)
