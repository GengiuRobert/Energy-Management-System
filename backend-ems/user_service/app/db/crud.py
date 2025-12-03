from sqlalchemy.orm import Session
from . import models
from app.schemas.user import UserCreate, UserUpdate

def get_users(db: Session):
    return db.query(models.User).all()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_name(db: Session, name: str):
    return db.query(models.User).filter(models.User.name == name).first()

def create_user(db: Session, user:UserCreate):
    db_user = models.User(name=user.name, role=user.role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db : Session, user_id: int, user_update: UserUpdate):
    db_user = get_user_by_id(db,user_id)
    
    if not db_user:
        return "not_found"

    updated_data = user_update.dict(exclude_unset = True)
    
    if 'name' in updated_data and updated_data['name'] != db_user.name:
        if get_user_by_name(db, updated_data['name']):
            return "name_already_in_use"
    
    for key, value in updated_data.items():
        setattr(db_user, key, value)
        
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int) -> bool:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        return False
    db.delete(user)
    db.commit()
    return True