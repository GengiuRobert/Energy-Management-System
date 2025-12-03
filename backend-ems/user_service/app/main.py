from fastapi import FastAPI
from .api import user
from app.db import models, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="User Management Service", root_path="/users")

app.include_router(user.router, tags=["Users"])

@app.get("/")
def root():
    return {"status": "User service is healthy!"}