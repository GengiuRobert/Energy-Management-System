from pydantic import BaseModel, Field
from typing import Optional

class DeviceBase(BaseModel):
    name: str = Field(min_length=3, max_length=50, example="DeviceA1")
    max_consumption: float = Field(gt=0, example=150.5)
    description: Optional[str] = Field(None, max_length=200, example="Description of the device")
    status: Optional[str] = Field(None, example="active")
    user_id : Optional[int] = None

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=50, example="UpdatedDeviceA1")
    max_consumption: Optional[float] = Field(None, gt=0, example=200.0)
    description: Optional[str] = Field(None, max_length=200, example="Updated Description of the device")
    status: Optional[str] = Field(None, example="inactive")
    user_id : Optional[int] = None

class DeviceResponse(DeviceBase):
    id: int

    class Config:
        orm_mode = True