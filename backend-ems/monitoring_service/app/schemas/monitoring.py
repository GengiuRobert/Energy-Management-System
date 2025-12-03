from pydantic import BaseModel

class HourlyData(BaseModel):
    hour: int
    consumption: float

    class Config:
        orm_mode = True