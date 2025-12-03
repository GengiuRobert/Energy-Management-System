from contextlib import asynccontextmanager
from app.consumer import start_notification_consumer
import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query, HTTPException
from schemas.notification import NotificationData
from app.websocket_manager import manager
import json

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Communication Service is starting...")
    start_notification_consumer()  
    
    yield
    
    print("Communication Service is stopping...")

app = FastAPI(title="Communication Service", root_path="/communication", lifespan=lifespan)


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
AI_ENABLED = bool(GEMINI_API_KEY)
ai_client = None
if AI_ENABLED:
    try:
        import google.generativeai as genai 
        
        genai.configure(api_key=GEMINI_API_KEY)
        
        ai_model = genai.GenerativeModel('gemini-2.5-flash') 
        
        print("AI Support: Gemini Model initialized")
    except ImportError:
        print("AI Support: google.generativeai not installed.") 
        AI_ENABLED = False
    except Exception as e:
        print(f"AI Support: Failed to initialize Gemini - {e}")
        AI_ENABLED = False
else:
    print("AI Support: Disabled (GEMINI_API_KEY not found)")


@app.get("/")
def root():
    return {"status": "Communication service is healthy!"}


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str, role: str = Query("client")):
    await manager.connect(websocket, user_id, role)
    
    try:
        while True:
            data = await websocket.receive_text()
            print(f"[WS] Received from {role} (user {user_id}): {data}")
            
            if role == "client":
                use_ai_for_message = False
                actual_message = data
                
                try:
                    msg_data = json.loads(data)
                    if isinstance(msg_data, dict) and "message" in msg_data:
                        actual_message = msg_data["message"]
                        use_ai_for_message = msg_data.get("ai_mode", False)
                except json.JSONDecodeError:
                    pass
                
                if use_ai_for_message and AI_ENABLED:
                    response = await get_ai_response(actual_message)
                    await websocket.send_text(f"AI: {response}")
                    print(f"[WS] Sent AI response to client {user_id}")
                else:
                    response = process_message_rules(actual_message)        
                
                    if response:
                        await websocket.send_text(f"System: {response}")
                        print(f"[WS] Sent auto-response to client {user_id}: {response}")
                    else:
                        fallback_message = "I can't handle this request. Your message will be redirected to an admin who will assist you shortly."
                        await websocket.send_text(f"System: {fallback_message}")
                        
                        msg_to_admin = json.dumps({"from_user": user_id, "message": actual_message})
                        await manager.broadcast_to_admins(msg_to_admin)
                        print(f"[WS] Forwarded to admins from client {user_id}")
            
            elif role == "admin":
                try:
                    admin_msg = json.loads(data)
                    target_user = str(admin_msg.get("to_user"))
                    message = admin_msg.get("message")
                    
                    if target_user and message:
                        await manager.send_personal_message(f"Admin: {message}", target_user)
                        print(f"[WS] Admin {user_id} sent message to user {target_user}")
                    else:
                        await websocket.send_text("Error: JSON must contain 'to_user' and 'message' fields")
                        
                except json.JSONDecodeError:
                    await websocket.send_text(f"Error: Invalid JSON format. Use {{\"to_user\": \"2\", \"message\": \"{data}\"}}")
                    print(f"[WS] Admin {user_id} sent invalid format: {data}")
        
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id, role)

def process_message_rules(message: str) -> str | None:
    msg_lower = message.lower()
    
    if "hello" in msg_lower or "hi" in msg_lower:
        return "Hello! How can I help you with your energy consumption?"
    elif "program" in msg_lower or "schedule" in msg_lower:
        return "Our support team is available 24/7 via chat."
    elif "contact" in msg_lower:
        return "You are chatting with us right now! Or email support@ems.com."
    elif "help" in msg_lower:
        return "I can assist you with: device management, consumption monitoring, billing questions."
    elif "price" in msg_lower or "cost" in msg_lower:
        return "Current energy rate is $0.12/kWh. Check your consumption in the dashboard."
    elif "device" in msg_lower:
        return "You can view and manage your devices in the Devices page."
    elif "consumption" in msg_lower:
        return "Your hourly consumption is tracked automatically. Check the monitoring page for details."
    elif "bill" in msg_lower or "invoice" in msg_lower:
        return "Billing occurs monthly. You'll receive an invoice via email."
    elif "support" in msg_lower:
        return "You're already connected to support! An admin will respond if needed."
    elif "thank" in msg_lower:
        return "You're welcome! Feel free to ask anything else."
    
    return None

async def get_ai_response(message: str) -> str:
    if not AI_ENABLED or not ai_model:
        return "AI support is currently unavailable."
    
    try:
        prompt = f"""You are a helpful customer support assistant for an Energy Management System (EMS). 
The user asked: "{message}"

Provide a helpful, concise response (max 2-3 sentences) related to energy consumption, device management, or billing.
If the question is unrelated to energy management, politely redirect them to relevant topics."""

        response = ai_model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"[AI] Error generating response: {e}")
        return "I'm having trouble processing your request. Please try again or contact an administrator."
