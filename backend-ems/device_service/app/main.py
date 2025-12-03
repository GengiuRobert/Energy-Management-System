from fastapi import FastAPI
from .api import device
from app.db import models, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Device Management Service", root_path="/devices")

app.include_router(device.router, tags=["Devices"])

@app.get("/")
def root():
    return {"status": "Device service is healthy!"}