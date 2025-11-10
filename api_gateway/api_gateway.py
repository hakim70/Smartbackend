import asyncio

import uvicorn
import httpx
from fastapi import FastAPI, HTTPException,Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
import websockets
from fastapi.middleware.cors import CORSMiddleware





app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


SERVICES = {
    "user_management":"http://localhost:8006",
    "reader":"http://localhost:8001",
    "processor":"http://localhost:8002",
    "notificator":"http://localhost:8007",
    "streamer":"http://localhost:8003",
    "logger":"http://localhost:8008",
    "authenticator":"http://localhost:8005",
    
}




#  Function to forward requests to the appropriate service

async def forward_request(
    service_url: str,
    method: str,
    path: str,
    body=None,
    headers=None,
    is_form=False 
):
    async with httpx.AsyncClient() as client:
        url = f"{service_url}{path}"
        if is_form:
            response = await client.request(method, url, data=body, headers=headers)
        else:
            response = await client.request(method, url, json=body, headers=headers)
        return response

    
    
    


@app.api_route("/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def gateway(service: str, path: str, request: Request):
    if service not in SERVICES:
        raise HTTPException(status_code=404, detail="Service not found")

    service_url = SERVICES[service]
    headers = dict(request.headers)
    method = request.method

    body = None
    is_form = False

    if method in ["POST", "PUT", "PATCH"]:
        content_type = headers.get("content-type", "")
        if "application/json" in content_type:
            try:
                body = await request.json()
            except Exception:
                raise HTTPException(status_code=400, detail="Invalid JSON body")
        #HANDLE THE LOGIIN APPLICATION FORM
        elif "application/x-www-form-urlencoded" in content_type:
            form = await request.form()
            body = dict(form)
            is_form = True

    response = await forward_request(service_url, method, f"/{path}", body, headers, is_form)

    return JSONResponse(status_code=response.status_code, content=response.json())







@app.websocket("/{service}/ws/{path:path}")
async def gateway_websocket(websocket: WebSocket, service: str, path: str):
    if service not in SERVICES:
        await websocket.close(code=4000)
        return

    # Convert "http://localhost:8003" -> "ws://localhost:8003"
    service_url = SERVICES[service].replace("http", "ws")
    target_url = f"{service_url}/ws/{path}"

    await websocket.accept()

    try:
        async with websockets.connect(target_url) as backend_ws:

            async def client_to_backend():
                try:
                    while True:
                        data = await websocket.receive_bytes()
                        await backend_ws.send(data)
                except WebSocketDisconnect:
                    await backend_ws.close()
                except Exception as e:
                    print("client_to_backend error:", e)

            async def backend_to_client():
                try:
                    while True:
                        data = await backend_ws.recv()
                        if isinstance(data, str):
                            await websocket.send_text(data)
                        else:
                            await websocket.send_bytes(data)
                except Exception as e:
                    print("backend_to_client error:", e)
                    await websocket.close()

            await asyncio.gather(client_to_backend(), backend_to_client())

    except Exception as e:
        print(f"WebSocket proxy error: {e}")
        await websocket.close(code=1011)

        
        
        
        
        


if __name__ == "__main__":
    uvicorn.run("api_gateway:app", host="0.0.0.0", port=8000, reload=True)




        
        