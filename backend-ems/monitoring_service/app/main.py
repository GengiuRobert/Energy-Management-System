from fastapi import FastAPI
from contextlib import asynccontextmanager 
from app.db import models, database
from app.api import monitoring 
from app.consumers import start_all_consumers 

models.Base.metadata.create_all(bind=database.engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Monitoring Service is starting...")
    start_all_consumers() 
    
    yield 
    
    print("Monitoring Service is stopping...")

app = FastAPI(title="Monitoring Service", lifespan=lifespan, root_path="/monitoring")

app.include_router(monitoring.router,tags=["Monitoring"])

@app.get("/")
def root():
    return {"status": "Monitoring service is healthy!"}