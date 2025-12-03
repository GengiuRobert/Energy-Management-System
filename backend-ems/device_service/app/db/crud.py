from sqlalchemy.orm import Session
from . import models
from app.schemas.device import DeviceCreate, DeviceUpdate

def get_devices(db:Session):
    return db.query(models.Device).all()

def get_device_by_id(db:Session, device_id: int):
    return db.query(models.Device).filter(models.Device.id == device_id).first()

def get_devices_by_user(db:Session, user_id: int):
    return db.query(models.Device).filter(models.Device.user_id == user_id).all()

def create_device(db:Session, device:DeviceCreate):
    db_device = models.Device(
        name=device.name,
        max_consumption=device.max_consumption,
        description=device.description,
        status=device.status,
        user_id=device.user_id
    )
    
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

def update_device(db:Session, device_id:int, device_update: DeviceUpdate):
    db_device = get_device_by_id(db,device_id)
    
    if not db_device:
        return None
    
    updated_data = device_update.dict(exclude_unset=True)
    for key, value in updated_data.items():
        setattr(db_device,key,value)
        
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

def delete_device(db:Session, device_id: int):
    db_device = get_device_by_id(db, device_id)
    
    if not db_device:
        return None
    
    db.delete(db_device)
    db.commit()
    return True