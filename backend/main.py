import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from proxy_core import start_proxy

app = FastAPI(title="AetherProxy API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass
manager = ConnectionManager()

def network_inspector_callback(direction, data):
    """Esta función es ejecutada por proxy_core cada vez que pasan bytes"""
    try:
        raw_text = data.decode('utf-8', errors='ignore')
    except:
        raw_text = "[Datos Binarios no legibles]"
    payload = {
        "direction": direction,
        "size": len(data),
        "preview": raw_text[:500]
    }
    
    asyncio.run_coroutine_threadsafe(manager.broadcast(payload), asyncio.get_event_loop())

@app.on_event("startup")
async def startup_event():
 asyncio.create_task(start_proxy(
    proxy_port=8080, 
    target_host='127.0.0.1', 
    target_port=8000,
    callback=network_inspector_callback
))

@app.websocket("/ws/traffic")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)