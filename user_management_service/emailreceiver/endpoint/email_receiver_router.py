import logging
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from shared.database.users_db import get_users_db
from emailreceiver.repository.email_receiver_repository import EmailReceiverRepository
from emailreceiver.service.email_receiver_service import EmailReceiverService
from emailreceiver.dto.email_request import CreateEmailRequest, UpdateEmailRequest
from emailreceiver.dto.email_response import EmailResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/email-receiver", tags=["email_receiver"])

def get_service(db: AsyncSession = Depends(get_users_db)):
    repository = EmailReceiverRepository(db)
    return EmailReceiverService(repository, db)

@router.post("/create", response_model=EmailResponse, status_code=status.HTTP_201_CREATED)
async def create_email(request: CreateEmailRequest, service: EmailReceiverService = Depends(get_service)):
    logger.debug(f"Received create email request: {request.dict()}")
    try:
        return await service.create_email(request)
    except HTTPException as e:
        logger.error(f"HTTP error creating email receiver: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating email receiver: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/get/{id}", response_model=EmailResponse)
async def get_email(id: int, service: EmailReceiverService = Depends(get_service)):
    try:
        receiver = await service.get_email(id)
        if not receiver:
            raise HTTPException(status_code=404, detail="Email receiver not found")
        return receiver
    except HTTPException as e:
        logger.error(f"HTTP error getting email receiver {id}: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting email receiver {id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/get_all", response_model=List[EmailResponse])
async def get_all_emails(service: EmailReceiverService = Depends(get_service)):
    try:
        return await service.get_all_emails()
    except HTTPException as e:
        logger.error(f"HTTP error getting all email receivers: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting all email receivers: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/get_by_supervisor/{supervisor_id}", response_model=List[EmailResponse])
async def get_emails_by_supervisor(supervisor_id: int, service: EmailReceiverService = Depends(get_service)):
    try:
        return await service.get_emails_by_supervisor(supervisor_id)
    except HTTPException as e:
        logger.error(f"HTTP error getting email receivers for supervisor {supervisor_id}: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting email receivers for supervisor {supervisor_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/get_by_email/{email}", response_model=EmailResponse)
async def get_email_by_email(email: str, service: EmailReceiverService = Depends(get_service)):
    try:
        receiver = await service.get_email_by_address(email)
        if not receiver:
            raise HTTPException(status_code=404, detail="Email receiver not found")
        return receiver
    except HTTPException as e:
        logger.error(f"HTTP error getting email receiver by email {email}: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting email receiver by email {email}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/update/{id}", response_model=EmailResponse)
async def update_email(id: int, request: UpdateEmailRequest, service: EmailReceiverService = Depends(get_service)):
    try:
        return await service.update_email(id, request)
    except HTTPException as e:
        logger.error(f"HTTP error updating email receiver {id}: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error updating email receiver {id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/delete/{id}/actor/{actor}", status_code=status.HTTP_200_OK)
async def delete_email(id: int, actor: str, service: EmailReceiverService = Depends(get_service)):
    try:
        await service.delete_email(id, actor)
        return {"message": "EmailReceiver deleted successfully"}
    except HTTPException as e:
        logger.error(f"HTTP error deleting email receiver {id}: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error deleting email receiver {id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")