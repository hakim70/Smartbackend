import traceback
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from shared.database.users_db import get_users_db
from email.repository.email_repository import EmailRepository
from email.service.email_service import EmailService
from email.dto.email_request import CreateEmailRequest, UpdateEmailRequest
from email.dto.email_response import EmailResponse
from sqlalchemy.ext.asyncio import AsyncSession


email_router = APIRouter(prefix="/email", tags=["email"])


def get_email_service(db: AsyncSession = Depends(get_users_db)):
    repository = EmailRepository(db)
    return EmailService(repository, db)


@email_router.post("/create", response_model=EmailResponse, status_code=status.HTTP_201_CREATED)
async def create_email(request: CreateEmailRequest, service: EmailService = Depends(get_email_service)):
    return await service.create_email(request)


@email_router.get("/get/{email_id}", response_model=EmailResponse, status_code=status.HTTP_200_OK)
async def get_email(email_id: int, service: EmailService = Depends(get_email_service)):
    return await service.get_email(email_id)


@email_router.get("/get_all", response_model=List[EmailResponse], status_code=status.HTTP_200_OK)
async def get_all_emails(service: EmailService = Depends(get_email_service)):
    try:
        return await service.get_all_emails()
    except Exception as e:
        print("Route error:", e)
        traceback.print_exc()
        raise


@email_router.get("/get_by_supervisor/{supervisor_id}", response_model=List[EmailResponse], status_code=status.HTTP_200_OK)
async def get_emails_by_supervisor(supervisor_id: int, service: EmailService = Depends(get_email_service)):
    return await service.get_emails_by_supervisor(supervisor_id)


@email_router.put("/update/{email_id}", response_model=EmailResponse, status_code=status.HTTP_200_OK)
async def update_email(email_id: int, request: UpdateEmailRequest, service: EmailService = Depends(get_email_service)):
    return await service.update_email(email_id, request)


@email_router.delete("/delete/{email_id}/actor/{actor}", status_code=status.HTTP_200_OK)
async def delete_email(email_id: int, actor: str, service: EmailService = Depends(get_email_service)):
    await service.delete_email(email_id=email_id, actor=actor)
    return {"message": "Email deleted successfully"}


@email_router.get("/get_by_email/{email_address}", response_model=EmailResponse, status_code=status.HTTP_200_OK)
async def get_email_by_address(email_address: str, service: EmailService = Depends(get_email_service)):
    return await service.get_email_by_address(email_address)