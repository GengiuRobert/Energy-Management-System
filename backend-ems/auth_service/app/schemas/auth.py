from pydantic import BaseModel, Field
from typing import Optional

class UserRegister(BaseModel):
    username: str = Field(
        min_length=3, 
        max_length=20, 
        pattern="^[a-zA-Z0-9_]+$",
        example="IonPopescu"
    )
    password: str = Field(min_length=8, example="password123")
    role: Optional[str] =  Field(None, example="client")
    
class UserLogin(BaseModel):
    username: str = Field(example="IonPopescu")
    password: str = Field(min_length=8, example="password123")

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    id: int
    username: str
    is_active: bool

    class Config:
        orm_mode = True