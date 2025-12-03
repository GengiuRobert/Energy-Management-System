from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from app.db import crud,database
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from common.utils import require_role, is_admin_or_internal_service
from common.rabbitmq_client import publish_message, SYNC_EXCHANGE
import os
import httpx

router = APIRouter()

@router.get("/all",
            response_model=list[UserResponse], 
            dependencies=[Depends(require_role("admin"))], 
            summary="(Admin) Get all user profiles",
            description="[Admin Only] Retrieves a complete list of all user profiles from the user database.")
def get_users(db: database.DBSession):
    return crud.get_users(db)

@router.get("/{user_id}",
    response_model=UserResponse, 
    summary="Get user profile by ID",
    description="Retrieves a single user profile by their ID. This is a public-facing endpoint (within the cluster) used for validation by other services.")
def get_user(user_id: int, db: database.DBSession):
    user = crud.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@router.get("/by-name/{name}",
    response_model=UserResponse, 
    summary="Get user profile by name",
    description="Retrieves a single user profile by their username. This is used by the Auth Service during the login process.")
def get_user_by_name(name: str, db: database.DBSession):
    user = crud.get_user_by_name(db, name)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@router.post("/",
    response_model=UserResponse, 
    dependencies=[Depends(is_admin_or_internal_service)], 
    summary="(Internal / Admin) Create a new user profile",
    description="[Internal or Admin Only] Creates a new user profile in the user database. This is normally called by the Auth Service during registration.")
def create_user(user: UserCreate, db: database.DBSession):
    db_user = crud.get_user_by_name(db, user.name)
    if db_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already registered")
    
    new_user = crud.create_user(db, user=user)
    
    message_body = {"id": new_user.id, "name": new_user.name, "role": new_user.role}
    publish_message(exchange_name=SYNC_EXCHANGE, routing_key="user.created", body=message_body)
    
    return new_user

@router.put("/{user_id}", 
    response_model=UserResponse, 
    dependencies=[Depends(require_role("admin"))], 
    summary="(Admin) Update a user's profile",
    description="[Admin Only] Updates a user's details, such as their name or role.")
def update_user(user_id:int, user_update: UserUpdate, db: database.DBSession):
    result = crud.update_user(db,user_id,user_update)
    
    if result == 'not_found':
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if result == 'name_already_in_use':
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already in use")
    
    return result

@router.delete("/{user_id}", 
               status_code=status.HTTP_204_NO_CONTENT, 
               dependencies= [Depends(is_admin_or_internal_service)], 
               summary="(Internal / Admin) Delete a user profile",
                description="[Internal or Admin Only] Deletes a user profile. Before deletion, this endpoint calls the Device Service to find all associated devices and update their 'user_id' to 0 (Unassigned).")
async def delete_user(user_id: int, db: database.DBSession):

    DEVICE_SERVICE_URL = os.getenv("DEVICE_SERVICE_URL")
    INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY")
    
    user_to_delete = crud.get_user_by_id(db, user_id)
    if not user_to_delete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if not DEVICE_SERVICE_URL:
        print("Warning: DEVICE_SERVICE_URL not set. Skipping device update.")
    elif not INTERNAL_API_KEY:
         print("Warning: INTERNAL_API_KEY not set for user_service. Cannot call device_service securely.")
    else:
        headers = {"X-Internal-Secret": INTERNAL_API_KEY} 
        devices_to_update = []
        try:
            async with httpx.AsyncClient() as client:
                get_resp = await client.get(f"{DEVICE_SERVICE_URL}/devices/by-user/{user_id}", headers=headers)

                if get_resp.status_code == 200:
                    devices_to_update = get_resp.json()
                elif get_resp.status_code != 404:
                    get_resp.raise_for_status()

                for device in devices_to_update:
                    device_id = device.get("id")
                    if device_id:
                        update_payload = {"user_id": 0}
                        put_resp = await client.put(f"{DEVICE_SERVICE_URL}/devices/{device_id}", json=update_payload, headers=headers)
                        if put_resp.status_code != 200:
                            print(f"Warning: Failed to update device {device_id}. Status: {put_resp.status_code}, Detail: {put_resp.text}")

        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update associated devices") from e
        except Exception as e:
             raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unexpected error during device update") from e

    deleted = crud.delete_user(db, user_id)
    if not deleted:
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User could not be deleted after device update attempt.")
     
    publish_message(exchange_name = SYNC_EXCHANGE, routing_key= "user.deleted", body = {"id": user_id})

    return None