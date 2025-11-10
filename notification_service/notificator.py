import asyncio
from fastapi import FastAPI, HTTPException, WebSocket, Depends
from fastapi.concurrency import asynccontextmanager
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path as FilePath
import uvicorn
import os
from service.notificationService import run_kafka_consumer
from shared.database.users_db import get_users_db
from sqlalchemy.ext.asyncio import AsyncSession
from repository.notificationRepository import NotificationRepository
from sqlalchemy.orm import configure_mappers

# Configure SQLAlchemy mappers before startup
configure_mappers()

# Store connected WebSocket clients
connected_clients = set()

# Lifespan event
@asynccontextmanager
async def lifespan(app: FastAPI):
    loop = asyncio.get_running_loop()
    consumer_task = asyncio.create_task(run_kafka_consumer(loop, connected_clients))
    yield
    consumer_task.cancel()
    try:
        await consumer_task
    except asyncio.CancelledError:
        pass

# Create FastAPI app
app = FastAPI(lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure image directory exists
image_dir = FilePath("../notification_service/frames_with_detection").resolve()
os.makedirs(image_dir, exist_ok=True)

# Mount static image directory
app.mount(
    "/frames_with_detection",
    StaticFiles(directory=str(image_dir)),
    name="frames_with_detection"
)

# WebSocket endpoint for real-time notifications
@app.websocket("/get_realtime_notifications")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print(f"WebSocket client connected: {id(websocket)}")
    connected_clients.add(websocket)
    try:
        while True:
            await websocket.receive_text()  # Keep the connection alive
    except Exception as e:
        print(f"WebSocket client disconnected: {id(websocket)} - {str(e)}")
    finally:
        if websocket in connected_clients:
            connected_clients.remove(websocket)

# Endpoint to return a specific image
@app.get("/get_image/{image_path:path}")
async def get_image(image_path: str):
    # Remove any leading slash that might be present
    if image_path.startswith('/'):
        image_path = image_path[1:]
        
    # Construct absolute path
    image_file = FilePath(image_path).resolve()
    
    # Log the requested path for debugging
    print(f"Image requested: {image_path}")
    print(f"Absolute path: {image_file}")
    
    if not image_file.exists() or not image_file.is_file():
        # Try alternate path
        alt_path = FilePath(f"../notification_service/{image_path}").resolve()
        print(f"Trying alternate path: {alt_path}")
        
        if not alt_path.exists() or not alt_path.is_file():
            raise HTTPException(status_code=404, detail=f"Image not found at {image_path} or {alt_path}")
        image_file = alt_path
    
    allowed_extensions = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
    if image_file.suffix.lower() not in allowed_extensions:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    
    return FileResponse(image_file)

# Async endpoint to return all notifications
@app.get("/get_all_notifications")
async def get_all_notifications(db: AsyncSession = Depends(get_users_db)):
    try:
        repository = NotificationRepository(db)
        notifications = await repository.get_all()
        return notifications
    finally:
        await db.close()




# Status endpoint to check if service is running
@app.get("/health")
async def status():
    return {"message" : "Notificator is up and running"  }



if __name__ == "__main__":
    uvicorn.run("notificator:app", host="0.0.0.0", port=8007, reload=True)
