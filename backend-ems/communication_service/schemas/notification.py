from pydantic import BaseModel


class NotificationData(BaseModel):
    type: str
    notification_id: int
    device_id: int
    device_name: str
    consumption: float
    limit: float
    timestamp: str
    message: str
    is_read: int = 0