import logging
from fastapi import HTTPException
from emailreceiver.dto.email_request import CreateEmailRequest, UpdateEmailRequest
from shared.model.email.emailreceiver import EmailReceiver
from shared.model.log.log_request import LogRequest
from shared.shared_service.log_service.log_service import SharedService
from supervisor.repository.supervisor_repository import SupervisorRepository
from shared.model.sector.sector import Sector
from sqlalchemy.future import select

logger = logging.getLogger(__name__)

class EmailReceiverService:
    def __init__(self, repository, db_session):
        self.repository = repository
        self.db = db_session
        self.supervisor_repository = SupervisorRepository(self.db)
        self.sharedService = SharedService(self.db)

    async def create_email(self, request: CreateEmailRequest):
        logger.debug(f"Creating email receiver with payload: {request.dict()}")
        
        # Check if email exists
        if await self.repository.exists_by_email(request.email):
            logger.warning(f"Email {request.email} already exists")
            raise HTTPException(status_code=409, detail="Email already exists.")

        # Check if supervisor exists (if provided)
        if request.supervisor_id is not None:
            supervisor = await self.supervisor_repository.get_by_id(request.supervisor_id)
            if not supervisor:
                logger.warning(f"Supervisor with ID {request.supervisor_id} not found")
                raise HTTPException(status_code=400, detail=f"Supervisor with ID {request.supervisor_id} not found.")

        # Check if sector exists (if provided)
        if request.sector_id is not None:
            sector = await self.db.execute(select(Sector).filter(Sector.id == request.sector_id))
            sector = sector.scalar_one_or_none()
            if not sector:
                logger.warning(f"Sector with ID {request.sector_id} not found")
                raise HTTPException(status_code=400, detail=f"Sector with ID {request.sector_id} not found.")

        # Create the receiver
        receiver = EmailReceiver(
            supervisor_id=request.supervisor_id,
            sector_id=request.sector_id,
            email=request.email,
            full_name=request.full_name,
            phone_number=request.phone_number,
            ip_address=request.ip_address,
            actor=request.actor
        )

        # Log creation
        try:
            await self.sharedService.CreateLog(
                LogRequest.create_log_request(actor=request.actor, target_type="EMAIL_RECEIVER", target=request.email)
            )
            logger.debug(f"Log created for EmailReceiver: {request.email}")
        except Exception as log_error:
            logger.error(f"Failed to create log for EmailReceiver {request.email}: {str(log_error)}")

        try:
            return await self.repository.create(receiver)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error in create_email: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to create email receiver: {str(e)}")

    async def get_email(self, receiver_id: int):
        receiver = await self.repository.get_by_id(receiver_id)
        if not receiver:
            raise HTTPException(status_code=404, detail="Email receiver not found.")
        return receiver

    async def get_all_emails(self):
        return await self.repository.get_all()

    async def get_emails_by_supervisor(self, supervisor_id: int):
        supervisor = await self.supervisor_repository.get_by_id(supervisor_id)
        if not supervisor:
            raise HTTPException(status_code=404, detail="Supervisor not found.")
        return await self.repository.get_by_supervisor_id(supervisor_id)

    async def get_email_by_address(self, email_address: str):
        receiver = await self.repository.get_by_email_address(email_address)
        if not receiver:
            raise HTTPException(status_code=404, detail="Email receiver not found.")
        return receiver

    async def update_email(self, receiver_id: int, request: UpdateEmailRequest):
        receiver = await self.repository.get_by_id(receiver_id)
        if not receiver:
            raise HTTPException(status_code=404, detail="Email receiver not found.")

        if request.supervisor_id is not None:
            supervisor = await self.supervisor_repository.get_by_id(request.supervisor_id)
            if not supervisor:
                raise HTTPException(status_code=400, detail=f"Supervisor with ID {request.supervisor_id} not found.")

        if request.sector_id is not None:
            sector = await self.db.execute(select(Sector).filter(Sector.id == request.sector_id))
            sector = sector.scalar_one_or_none()
            if not sector:
                raise HTTPException(status_code=400, detail=f"Sector with ID {request.sector_id} not found.")

        existing_receiver = await self.repository.get_by_email_address(request.email)
        if existing_receiver and existing_receiver.id != receiver_id:
            raise HTTPException(status_code=409, detail="Email address already exists.")

        try:
            await self.sharedService.UpdateLog(
                LogRequest.update_log_request(actor=request.actor, target_type="EMAIL_RECEIVER", target=request.email)
            )
        except Exception as log_error:
            logger.error(f"Failed to create update log for EmailReceiver {request.email}: {str(log_error)}")

        receiver.supervisor_id = request.supervisor_id
        receiver.sector_id = request.sector_id
        receiver.email = request.email
        receiver.full_name = request.full_name
        receiver.phone_number = request.phone_number
        receiver.ip_address = request.ip_address
        receiver.actor = request.actor

        return await self.repository.update(receiver)

    async def delete_email(self, receiver_id: int, actor: str):
        receiver = await self.repository.get_by_id(receiver_id)
        if not receiver:
            raise HTTPException(status_code=404, detail="Email receiver not found.")

        try:
            await self.sharedService.DeleteLog(
                LogRequest.delete_log_request(actor=actor, target_type="EMAIL_RECEIVER", target=receiver.email)
            )
        except Exception as log_error:
            logger.error(f"Failed to create delete log for EmailReceiver {receiver.email}: {str(log_error)}")

        await self.repository.delete(receiver)