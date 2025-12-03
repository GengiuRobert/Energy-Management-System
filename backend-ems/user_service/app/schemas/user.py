from pydantic import BaseModel, Field, validator
from typing import Optional

class UserBase(BaseModel):
    name: str = Field(min_length=3, max_length=20, example="IonPopescu")
    role: Optional[str] = Field("client", example="client")  # roles: client, admin
    
    @validator('role')
    def validate_role(cls, v):
        if v not in ['client', 'admin']:
            raise ValueError('Role must be either "client" or "admin"')
        return v

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name : Optional[str] = Field(None, min_length=3, max_length=20, example="IonPop")
    role : Optional[str] = None
    
    @validator('role')
    def validate_role_update(cls, v):
        if v is not None and v not in ['client', 'admin']:
            raise ValueError('Role must be either "client" or "admin"')
        return v

class UserResponse(UserBase):
    id: int

    class Config:
        orm_mode = True    