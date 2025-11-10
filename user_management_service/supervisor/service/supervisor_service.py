from fastapi import HTTPException
from shared.model.log.log_request import LogRequest
from shared.shared_service.log_service.log_service import SharedService
from shared.model.role.role_names import RoleName
from supervisor.dto.supervisor_request import CreateSupervisorRequest
from shared.model.supervisor.supervisor import Supervisor
from utils.emailConfig.emailConfig import send_email
from utils.utils import hash_password









class SupervisorService:
    def __init__(self, supervisor_repository, role_repository, db_session):
        self.db = db_session
        self.supervisor_repository = supervisor_repository
        self.role_repository = role_repository
        self.sharedService = SharedService(self.db)









    async def create_supervisor(self, request: CreateSupervisorRequest):

        role = await self.role_repository.getRoleByRoleName(roleName=RoleName.SUPERVISOR.value)

        if await self.supervisor_repository.exists_by_email(request.email):
            raise HTTPException(status_code=400, detail="Supervisor already exists with this email.")
        if await self.supervisor_repository.exists_by_cin(request.cin):
            raise HTTPException(status_code=400, detail="Supervisor already exists with this CIN.")
        if await self.supervisor_repository.exists_by_phone_number(request.phoneNumber):
            raise HTTPException(status_code=400, detail="Supervisor already exists with this phone number.")

        new_supervisor = Supervisor(
            email=request.email,
            password=hash_password(request.password),
            fullName=request.fullName,
            phoneNumber=request.phoneNumber,
            cin=request.cin,
            type=RoleName.SUPERVISOR.value,
            isActive=True,
            role_id=role.id,
        )




        await self.sharedService.CreateLog(
            request=LogRequest.create_log_request(actor=request.actor, target_type="SUPERVISOR", target=request.email)
        )
        
        

        send_email(
            to=request.email,
            subject="WELCOME TO OUR TEAM SUPERVISOR " + request.fullName,
            content="HELLO" + " " + request.fullName + "\n " +
                    "WELCOME TO OUR TEAM SIR, WE ARE HAPPY TO HAVE YOU WITH US.\n YOUR PASSWORD IS: " + request.password
        )



        return await self.supervisor_repository.create(new_supervisor)






    async def get_supervisor(self, supervisor_id: int):
        supervisor = await self.supervisor_repository.get_by_id(supervisor_id)
        if not supervisor:
            raise HTTPException(status_code=404, detail="Supervisor not found.")
        return supervisor






    async def get_all_supervisors(self):
        return await self.supervisor_repository.get_all()







    async def update_supervisor(self, supervisor_id: int, request: CreateSupervisorRequest):

        supervisor = await self.supervisor_repository.get_by_id(supervisor_id)
        if not supervisor:
            raise HTTPException(status_code=404, detail="Supervisor not found.")

        if await self.supervisor_repository.exists_by_email(request.email) and supervisor.email != request.email:
            raise HTTPException(status_code=400, detail="Supervisor already exists with this email.")

        if await self.supervisor_repository.exists_by_cin(request.cin) and supervisor.cin != request.cin:
            raise HTTPException(status_code=400, detail="Supervisor already exists with this CIN.")

        if await self.supervisor_repository.exists_by_phone_number(request.phoneNumber) and supervisor.phoneNumber != request.phoneNumber:
            raise HTTPException(status_code=400, detail="Supervisor already exists with this phone number.")

        supervisor.email = request.email
        supervisor.fullName = request.fullName
        supervisor.password = hash_password(request.password)
        supervisor.phoneNumber = request.phoneNumber
        supervisor.cin = request.cin

        await self.sharedService.UpdateLog(
            request=LogRequest.update_log_request(actor=request.actor, target_type="SUPERVISOR", target=request.email)
        )

        return await self.supervisor_repository.update(supervisor)







    async def delete_supervisor(self, supervisor_id: int, actor: str):
        supervisor = await self.supervisor_repository.get_by_id(supervisor_id)
        if not supervisor:
            raise HTTPException(status_code=404, detail="Supervisor not found.")

        await self.sharedService.DeleteLog(
            request=LogRequest.delete_log_request(actor=actor, target_type="SUPERVISOR", target=supervisor.email)
        )
        await self.supervisor_repository.delete(supervisor)
