from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.db import crud, database
from app.schemas.monitoring import HourlyData
from common.utils import require_role 
from typing import List
import datetime

router = APIRouter()

@router.get(
    "/by-device/{device_id}",
    response_model=List[HourlyData],
    summary="(Client) Get hourly consumption for a device",
    description="[Client Only] Retrieves aggregated hourly energy consumption for a specific device on a specific date (YYYY-MM-DD)."
)
def get_device_consumption_by_day(
    device_id: int, 
    db: database.DBSession,
    date_str: str = Query(..., example="2025-11-04"),
    token_payload: dict = Depends(require_role("client"))
):
    user_id = token_payload.get("id")
    if not crud.check_device_owner(db, user_id, device_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access denied: You do not own this device."
        )
    
    try:
        date_obj = datetime.date.fromisoformat(date_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Invalid date format. Use YYYY-MM-DD."
        )
        
    db_data = crud.get_hourly_consumption(db, device_id, date_obj)
    
    hourly_map = {hour: 0.0 for hour in range(24)} 
    
    for item in db_data:
        hourly_map[item.timestamp_hour.hour] = round(item.total_consumption, 4) 
    
    response_data = [{"hour": hour, "consumption": consumption} for hour, consumption in hourly_map.items()]
        
    return response_data

@router.get("/notifications/{user_id}")
def get_notifications(user_id: int, db: database.DBSession, unread_only: bool = False):
    notifications = crud.get_user_notifications(db, user_id, unread_only)
    return {
        "user_id": user_id,
        "notifications": [
            {
                "id": n.id,
                "device_id": n.device_id,
                "timestamp": n.timestamp.isoformat(),
                "message": n.message,
                "is_read": n.is_read
            } for n in notifications
        ]
    }

@router.post("/notifications/{notification_id}/read")
def mark_as_read(notification_id: int, db: database.DBSession,):
    notification = crud.mark_notification_read(db, notification_id)
    if notification:
        return {"status": "marked_as_read", "notification_id": notification_id}
    return {"status": "not_found"}