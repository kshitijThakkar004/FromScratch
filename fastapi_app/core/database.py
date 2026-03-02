from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from core.config import settings

engine=create_engine(settings.DATABASE_URL)#This creates an engine that connects to the db when the user queries. uses lazy connection
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)#This creates a session for when we run this. autocommit=false reduces the mistake commits
Base=declarative_base()#This tracks data related to the database like the metadata,tracks all models,etc.