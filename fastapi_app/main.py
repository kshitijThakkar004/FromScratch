from fastapi import FastAPI
from core.config import settings
from core.database import Base, engine
from models import documents,item

Base.metadata.create_all(bind=engine)

app=FastAPI(title=settings.APP_Name,debug=settings.Debug)

@app.get("/health",tags=['system'])#tags is a good practice as it groups endpoints according to tags making it easier for documentation
def health_check():
    return{"status":"ok","app":settings.APP_Name}