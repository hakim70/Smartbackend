from fastapi import HTTPException
from email.dto.email_request import CreateEmailRequest, UpdateEmailRequest

from shared.model.log.log_request import LogRequest
from shared.shared_service.log_service.log_service import SharedService
from shared.model.email.email import Email
from supervisor.repository.supervisor_repository import SupervisorRepository


class EmailService:
    def __init__(self, repository, db_session):
        self.repository = repository
        self.db = db_session
        self.supervisor_repository = SupervisorRepository(self.db)
        self.sharedService = SharedService(self.db)

    async def create_email(self, request: CreateEmailRequest):
        # Check if email already exists
        if await self.repository.exists_by_email(request.email):
            raise HTTPException(status_code=409, detail="Email already exists.")

        # Check if supervisor exists
        supervisor = await self.supervisor_repository.get_by_id(request.supervisor_id)
        if not supervisor:
            raise HTTPException(status_code=400, detail="Supervisor not found.")

        # Check if this supervisor already has this email
        if await self.repository.exists_by_supervisor_and_email(request.supervisor_id, request.email):
            raise HTTPException(status_code=409, detail="This supervisor already has this email address.")

        new_email = Email(
            supervisor_id=request.supervisor_id,
            email=request.email,
            full_name=request.full_name,
            phone_number=request.phone_number,
        )

        await self.sharedService.CreateLog(
            request=LogRequest.create_log_request(
                actor=request.actor, 
                target_type="EMAIL", 
                target=request.email
            )
        )

        return await self.repository.create(new_email)

    async def get_email(self, email_id: int):
        email = await self.repository.get_by_id(email_id)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found.")
        return email

    async def get_all_emails(self):
        emails = await self.repository.get_all()
        return emails

    async def get_emails_by_supervisor(self, supervisor_id: int):
        # Check if supervisor exists
        supervisor = await self.supervisor_repository.get_by_id(supervisor_id)
        if not supervisor:
            raise HTTPException(status_code=404, detail="Supervisor not found.")
        
        emails = await self.repository.get_by_supervisor_id(supervisor_id)
        return emails

    async def get_email_by_address(self, email_address: str):
        email = await self.repository.get_by_email_address(email_address)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found.")
        return email

    async def update_email(self, email_id: int, request: UpdateEmailRequest):
        email = await self.repository.get_by_id(email_id)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found.")

        # Check if supervisor exists
        supervisor = await self.supervisor_repository.get_by_id(request.supervisor_id)
        if not supervisor:
            raise HTTPException(status_code=400, detail="Supervisor not found.")

        # Check if the new email address already exists (excluding current email)
        existing_email = await self.repository.get_by_email_address(request.email)
        if existing_email and existing_email.id != email_id:
            raise HTTPException(status_code=409, detail="Email address already exists.")

        await self.sharedService.UpdateLog(
            request=LogRequest.update_log_request(
                actor=request.actor, 
                target_type="EMAIL", 
                target=request.email
            )
        )

        email.supervisor_id = request.supervisor_id
        email.email = request.email
        email.full_name = request.full_name
        email.phone_number = request.phone_number

        return await self.repository.update(email)

    async def delete_email(self, email_id: int, actor: str):
        email = await self.repository.get_by_id(email_id)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found.")

        await self.sharedService.DeleteLog(
            request=LogRequest.delete_log_request(
                actor=actor, 
                target_type="EMAIL", 
                target=email.email
            )
        )

        await self.repository.delete(email)