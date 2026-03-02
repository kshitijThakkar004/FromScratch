from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from core.database import Base


class Documents(Base):
    __tablename__="documents"
    id=Column(Integer,primary_key=True, index=True)
    content=Column(Text, nullable=False)
    source=Column(String,nullable=True)
    created_at=Column(DateTime(timezone=True),server_default=func.now())
