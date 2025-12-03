from fastapi import FastAPI
from app.db.database import Base, engine
from app.api import auth

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Auth Service", root_path="/auth")

app.include_router(auth.router, tags=["Authentication"])

@app.get("/")
def read():
    return {"status": "Auth service is healthy!"}