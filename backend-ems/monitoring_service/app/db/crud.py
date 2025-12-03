from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from . import models
import datetime

def upsert_synced_user(db: Session, user_data: dict):
    stmt = insert(models.User).values(
        id=user_data['id'], 
        name=user_data['name'], 
        role=user_data['role']
    )
    
    stmt = stmt.on_conflict_do_update(
        index_elements=['id'], 
        set_={'name': user_data['name'], 'role': user_data['role']} 
    )
    
    db.execute(stmt)
    db.commit()

def delete_synced_user(db: Session, user_id: int):
    db.query(models.User).filter(models.User.id == user_id).delete()
    db.commit()
    
def upsert_synced_device(db: Session, device_data: dict):
    stmt = insert(models.Device).values(
        id=device_data['id'], 
        name=device_data['name'], 
        user_id=device_data.get('user_id', 0),
        max_consumption=device_data.get('max_consumption')  
    ).on_conflict_do_update(
        index_elements=['id'],
        set_={
            'name': device_data['name'], 
            'user_id': device_data.get('user_id', 0),
            'max_consumption': device_data.get('max_consumption')  
        }
    )
    db.execute(stmt)
    db.commit()

def delete_synced_device(db: Session, device_id: int):
    db.query(models.Device).filter(models.Device.id == device_id).delete()
    db.commit()
    
def upsert_hourly_consumption(db: Session, device_id: int, timestamp: datetime.datetime, value: float):
    timestamp_hour = timestamp.replace(minute=0, second=0, microsecond=0)
    
    stmt = insert(models.HourlyConsumption).values(
        device_id=device_id,
        timestamp_hour=timestamp_hour,
        total_consumption=value 
    )
    
    stmt = stmt.on_conflict_do_update(
        index_elements=['device_id', 'timestamp_hour'], 
        set_={
            'total_consumption': models.HourlyConsumption.total_consumption + stmt.excluded.total_consumption
        }
    )
    
    db.execute(stmt)
    db.commit()
    
def get_hourly_consumption(db: Session, device_id: int, date: datetime.date):
    start_of_day = datetime.datetime.combine(date, datetime.time.min)
    end_of_day = datetime.datetime.combine(date, datetime.time.max)
    
    return db.query(models.HourlyConsumption).filter(
        models.HourlyConsumption.device_id == device_id,
        models.HourlyConsumption.timestamp_hour >= start_of_day,
        models.HourlyConsumption.timestamp_hour <= end_of_day
    ).order_by(models.HourlyConsumption.timestamp_hour).all()

def check_device_owner(db: Session, user_id: int, device_id: int) -> bool:
    device = db.query(models.Device).filter(
        models.Device.id == device_id,
        models.Device.user_id == user_id
    ).first()
    return device is not None

def get_daily_total_consumption(db: Session, device_id: int, date: datetime.date) -> float:
    start_of_day = datetime.datetime.combine(date, datetime.time.min)
    end_of_day = datetime.datetime.combine(date, datetime.time.max)
    
    result = db.query(
        func.sum(models.HourlyConsumption.total_consumption)
    ).filter(
        models.HourlyConsumption.device_id == device_id,
        models.HourlyConsumption.timestamp_hour >= start_of_day,
        models.HourlyConsumption.timestamp_hour <= end_of_day
    ).scalar()
    
    return result if result else 0.0

def create_notification(db: Session, user_id: int, device_id: int, timestamp: datetime.datetime, message: str):
    notification = models.Notification(
        user_id=user_id,
        device_id=device_id,
        timestamp=timestamp,
        message=message,
        is_read=0
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification

def get_user_notifications(db: Session, user_id: int, unread_only: bool = False):
    query = db.query(models.Notification).filter(models.Notification.user_id == user_id)
    if unread_only:
        query = query.filter(models.Notification.is_read == 0)
    return query.order_by(models.Notification.timestamp.desc()).all()

def mark_notification_read(db: Session, notification_id: int):
    notification = db.query(models.Notification).filter(models.Notification.id == notification_id).first()
    if notification:
        notification.is_read = 1
        db.commit()
    return notification