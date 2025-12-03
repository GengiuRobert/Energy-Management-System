from fastapi import HTTPException, Depends, status
from fastapi.params import Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, Callable
import os
import jwt

SECRET_KEY = os.getenv("SECRET_KEY", "defaultsecretkey")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "defaultinternalkey")

bearer_scheme = HTTPBearer()
optional_bearer_scheme = HTTPBearer(auto_error=False)

def require_role(required_role: Optional[str] = None) -> Callable:

    def dependency(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> dict:
        token = credentials.credentials
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        if required_role and payload.get("role") != required_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

        return payload

    return dependency

def is_admin_or_internal_service(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_bearer_scheme),
    x_internal_secret: Optional[str] = Header(None, include_in_schema=False)
):

    if INTERNAL_API_KEY and x_internal_secret and x_internal_secret == INTERNAL_API_KEY:
        return True
    
    if credentials:
        try:
            token = credentials.credentials
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            if payload.get("role") == "admin":
                return True 
        except (jwt.PyJWTError, AttributeError):
            pass
    
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")