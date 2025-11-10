from fastapi import  FastAPI

import uvicorn


from shared.database.users_db import get_users_db


from sector.endpoint.sector_endpoint import sector_router
from camera.endpoint.camera_endpoint import camera_router
from supervisor.endpoint.supervisor_endpoint import supervisor_router
from agent.endpoint.agent_endpoint import agent_router
from emailreceiver.endpoint.email_receiver_router import router
from fastapi.middleware.cors import CORSMiddleware

from role.service.role_service import RoleService
from admin.service.admin_service import AdminService
from admin.repository.admin_repository import AdminRepository
from role.repository.role_repository import RoleRepository



app = FastAPI()



## Middleware for CORS
# This allows cross-origin requests from any origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*","http://localhost:5173/*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



#add the project's routes

app.include_router(sector_router) #prefix /sector
app.include_router(camera_router) #prefix /camera
app.include_router(supervisor_router) #prefix /supervisor
app.include_router(agent_router) #prefix /agent
app.include_router(router) #prefix /email



#CREATE ROLES IF THE DON T EXISTS








@app.on_event("startup")
async def startup_event():
    async for db in get_users_db():
        try:
            await RoleService.init_roles(db)  # Ensure roles are initialized first

            # Now create AdminService AFTER roles are initialized
            role_repo = RoleRepository(db=db)
            admin_repo = AdminRepository(db=db)
            admin_service = AdminService(role_repository=role_repo)

            await admin_service.create_admin_if_not_exists(adminRepository=admin_repo, db=db)
        finally:
            pass
        break  # Use only one DB session



@app.get("/health")
def check_health():
    return {"status": "user_management_service is up and running"}


if __name__ == "__main__":
    uvicorn.run("user_management:app", host="0.0.0.0", port=8006, reload=True)




