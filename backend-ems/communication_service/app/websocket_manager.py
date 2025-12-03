from fastapi import WebSocket
from typing import Dict, List

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
        self.admin_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket, user_id: str, role: str):
        await websocket.accept()
        
        if role == "admin":
            self.admin_connections.append(websocket)
            print(f"Admin connected (User {user_id})")
        else:
            if user_id not in self.active_connections:
                self.active_connections[user_id] = []
            self.active_connections[user_id].append(websocket)
            print(f"Client {user_id} connected")

    def disconnect(self, websocket: WebSocket, user_id: str, role: str):
        if role == "admin":
            if websocket in self.admin_connections:
                self.admin_connections.remove(websocket)
                print(f"Admin {user_id} disconnected")
        else:
            if user_id in self.active_connections:
                if websocket in self.active_connections[user_id]:
                    self.active_connections[user_id].remove(websocket)
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
                print(f"Client {user_id} disconnected")

    async def send_personal_message(self, message: str, user_id: str):
        
        user_id = str(user_id)
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message)
                except Exception as e:
                    print(f"Error sending message to user {user_id}: {e}")

    async def broadcast_to_admins(self, message: str):
        for connection in self.admin_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                print(f"Error broadcasting to admin: {e}")

manager = ConnectionManager()