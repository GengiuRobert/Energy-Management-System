from fastapi import APIRouter, Depends, HTTPException, status
from app.db import crud,database
from app.schemas.device import DeviceCreate, DeviceResponse, DeviceUpdate
from common.utils import require_role, is_admin_or_internal_service
from typing import List, Optional
from fastapi.params import Header
from common.rabbitmq_client import publish_message, SYNC_EXCHANGE
import os, httpx

router = APIRouter()

async def is_internal_service(
    x_internal_secret: Optional[str] = Header(None, include_in_schema=False)
):
    internal_secret = os.getenv("INTERNAL_API_KEY")
        
    if not internal_secret or x_internal_secret != internal_secret:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for internal communication"
        )
    return True

async def get_validated_user_id(user_id: Optional[int]) -> int:
    USER_SERVICE_URL = os.getenv("USER_SERVICE_URL")
    INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY")
    
    if not user_id or user_id == 0:
        return 0

    if not USER_SERVICE_URL or not INTERNAL_API_KEY:
        return 0 

    headers = {"X-Internal-Secret": INTERNAL_API_KEY}
    
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{USER_SERVICE_URL}/users/{user_id}", headers=headers)
        
        if resp.status_code == 200:
            return user_id 
        elif resp.status_code == 404:
            return 0 
        else:
            return 0 
    
    except httpx.RequestError as e:
        return 0 
    except Exception as e:
        return 0 
  
@router.get("/all",
            response_model=List[DeviceResponse], 
            dependencies=[Depends(require_role("admin"))],
            summary="(Admin) Get all devices",
            description="[Admin Only] Retrieves a complete list of all devices in the system.")
def get_all_devices(db: database.DBSession):
    return crud.get_devices(db)

@router.post("/", 
            response_model=DeviceResponse, 
            status_code=status.HTTP_201_CREATED, 
            dependencies=[Depends(require_role("admin"))], 
            summary="(Admin) Add a new device",
            description="[Admin Only] Creates a new device. If a 'user_id' is provided, it is validated against the User Service. If the user ID is invalid, missing, or 0, the device's 'user_id' is set to 0 (Unassigned).")
async def add_device(device: DeviceCreate, db: database.DBSession):
    validated_user_id = await get_validated_user_id(device.user_id)
    device.user_id = validated_user_id
    
    new_device =  crud.create_device(db, device)
    
    message_body = {"id": new_device.id, "name": new_device.name, "user_id": new_device.user_id, "max_consumption": new_device.max_consumption}
    publish_message(exchange_name=SYNC_EXCHANGE, routing_key="device.created", body = message_body)
    
    return new_device

@router.get("/my-devices", 
    response_model=List[DeviceResponse], 
    summary="(Client) Get my assigned devices",
    description="[Client Only] Retrieves a list of all devices assigned to the currently authenticated client (based on the JWT token).")
def get_my_devices(db:database.DBSession, token_payload: dict = Depends(require_role("client"))):
    user_id_from_payload = token_payload.get("id")
    if user_id_from_payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    
    devices = crud.get_devices_by_user(db, user_id=user_id_from_payload)
    return devices

@router.get("/{device_id}", 
    response_model=DeviceResponse, 
    dependencies=[Depends(require_role("admin"))], 
    summary="(Admin) Get device by ID",
    description="[Admin Only] Retrieves detailed information for a single device by its ID.")
def get_device_by_id(db:database.DBSession, device_id:int):
    db_device = crud.get_device_by_id(db,device_id)
    
    if db_device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return db_device

@router.put("/{device_id}", 
    response_model=DeviceResponse, 
    dependencies=[Depends(is_admin_or_internal_service)], 
    summary="(Admin / Internal) Update a device",
    description="[Admin or Internal Service Only] Updates a device's details. If 'user_id' is provided, it is validated against the User Service and defaults to 0 if invalid. This endpoint is also used by the User Service to un-assign devices during user deletion.")
async def update_device_by_id(db:database.DBSession, device_id:int, device_update: DeviceUpdate):
    update_data = device_update.dict(exclude_unset=True)
    if "user_id" in update_data:
        validated_user_id = await get_validated_user_id(device_update.user_id)
        device_update.user_id = validated_user_id
    
    updated_device = crud.update_device(db, device_id, device_update)
    if updated_device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    
    message_body = {
        "id": updated_device.id, 
        "name": updated_device.name, 
        "user_id": updated_device.user_id,
        "max_consumption": updated_device.max_consumption
    }
    
    publish_message(SYNC_EXCHANGE, 'device.created', message_body)
    
    return updated_device

@router.delete("/{device_id}", 
    status_code=status.HTTP_204_NO_CONTENT, 
    dependencies=[Depends(require_role("admin"))], 
    summary="(Admin) Delete a device",
    description="[Admin Only] Permanently deletes a device from the system. This action does *not* affect any user accounts.")
def delete_device_by_id(db:database.DBSession, device_id:int):
    deleted = crud.delete_device(db,device_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

    publish_message(exchange_name=SYNC_EXCHANGE, routing_key="device.deleted", body = {"id": device_id}) 
    
    return None

@router.get("/by-user/{user_id_to_find}", 
    response_model=List[DeviceResponse], 
    dependencies=[Depends(is_internal_service)], 
    summary="(Internal) Get devices by User ID",
    description="[Internal Service Only] Retrieves all devices assigned to a specific user ID. Requires the X-Internal-Secret header for authorization. This is used by the User Service.")
def get_devices_for_user(user_id_to_find: int, db: database.DBSession):
    
    devices = crud.get_devices_by_user(db, user_id=user_id_to_find)
    return devices