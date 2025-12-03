from sqlalchemy.orm import Session
from . import models
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_user(db: Session, username: str, password: str):
    hashed_password = pwd_context.hash(password)
    db_user = models.AuthUser(username=username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.AuthUser).filter(models.AuthUser.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.AuthUser).filter(models.AuthUser.username == username).first()

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

def get_all_users(db: Session):
    return db.query(models.AuthUser).all()

def mark_user_deleting(db: Session, user_id: int) -> bool:
    user = db.query(models.AuthUser).filter(models.AuthUser.id == user_id).first()
    if not user:
        return False
    user.is_active = False
    db.add(user)
    db.commit()
    return True

def delete_user(db: Session, user_id: int) -> bool:
    user = db.query(models.AuthUser).filter(models.AuthUser.id == user_id).first()
    if not user:
        return False
    db.delete(user)
    db.commit()
    return True