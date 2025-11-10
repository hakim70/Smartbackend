from fastapi import FastAPI
import uvicorn
from log_endpoint.log_endpoint import log_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()




app.include_router(log_router)



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/health")
async def health_check():
    return {"message": "Logger service is up and running"}




if __name__ == "__main__":
    uvicorn.run("logger:app", host="0.0.0.0", port=8008, reload=True)




