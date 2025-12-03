from fastapi import APIRouter, HTTPException, Depends, status, Header
from app.db import crud, database
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserResponse
from common.utils import require_role
import os
import jwt
import datetime
import httpx

router = APIRouter()

@router.post("/register", 
    summary="Register a new user",
    description="Creates a new authentication entry in the auth database. On success, it calls the User Management Service to create a corresponding user profile. The first user named 'admin' gets the 'admin' role.")
def register_user(user: UserRegister, db: database.DBSession):
    existing_user = crud.get_user_by_username(db, user.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")
    
    new_user = crud.create_user(db, user.username, user.password)
    
    try:
        internal_secret = os.getenv("INTERNAL_API_KEY")
                
        headers = {"X-Internal-Secret": internal_secret}
        
        with httpx.Client() as client:
            user_role = user.role if user.role in ['client','admin'] else ("admin" if user.username == 'admin' else 'client')
            payload = {"name": user.username, "role": user_role}
            response = client.post(f"{os.getenv('USER_SERVICE_URL')}/users/", json=payload, headers=headers)
            response.raise_for_status()
    except httpx.HTTPError as e:
        crud.delete_user(db, new_user.id)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user profile") from e
    
    return {"message": "User registered successfully", "user_id": new_user.id}

@router.post(
    "/login", 
    response_model=TokenResponse,
    summary="Log in a user",
    description="Verifies credentials against the auth database. On success, it fetches the user's profile (including role) from the User Service and returns a signed JWT access token."
)
def login_user(user: UserLogin, db: database.DBSession):
    db_user = crud.get_user_by_username(db, user.username)
    if not db_user or not crud.verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    user_profile = None
    try:
        with httpx.Client() as client:
            response = client.get(f"{os.getenv('USER_SERVICE_URL')}/users/by-name/{user.username}")
            response.raise_for_status()
            user_profile = response.json()
    except httpx.HTTPError:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve user profile")
    
    if not user_profile or "id" not in user_profile:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="User profile is invalid or missing ID")
    
    token_data = {
        "sub": db_user.username,
        "id": user_profile.get("id"),
        "role": user_profile.get("role", "client"),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    
    token = jwt.encode(token_data, os.getenv("SECRET_KEY"), algorithm=os.getenv("ALGORITHM"))
    return TokenResponse(access_token=token, token_type="bearer")

@router.get("/users", 
    response_model=list[UserResponse],
    summary="(Admin) List all auth accounts",
    description="[Admin Only] Retrieves a list of all raw authentication accounts from the auth database. Primarily for debugging.")
def list_auth_users(db: database.DBSession):
    return crud.get_all_users(db)

@router.delete("/users/{user_id}", 
    status_code=status.HTTP_204_NO_CONTENT, 
    summary="(Admin) Delete a user account",
    description="[Admin Only] Orchestrates the full deletion of a user. It first calls the User Service to delete the profile (which triggers device un-assignment), and upon success, deletes the authentication account from the auth database.")
def delete_account(user_id: int, 
                   db: database.DBSession, 
                   token_payload=Depends(require_role("admin")), 
                   authorization: str = Header(..., alias ="Authorization")):
    
    role = token_payload.get("role")

    auth_user = crud.get_user_by_id(db, user_id)
    if not auth_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Authentication account not found")

    if role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    marked = crud.mark_user_deleting(db, user_id)
    if not marked:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found or already marked")

    headers = {"Authorization": authorization}
    
    try:
        with httpx.Client(headers=headers) as client:
            resp = client.delete(f"{os.getenv('USER_SERVICE_URL')}/users/{user_id}")
            resp.raise_for_status()
    except Exception as e:
        #rollback to active if user deletion in user service fails
        #happy case when auth_user.id == user_id
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to delete user profile: {e}") from e

    crud.delete_user(db, user_id)
    return None