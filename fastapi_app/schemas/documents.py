from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DocumentCreate(BaseModel):#document input
    content: str
    source: Optional[str]= None
class DocumentResponse(BaseModel):#document response
    id:int
    content: str
    source: str
    created_at: datetime

    class Config:
        from_attributes: True #allow for counverting ORM objects(Need to do again)

class IngestRequest(BaseModel):# taking multiple document inputs
    documents: list[DocumentCreate]

class QueryRequest(BaseModel):# Taking user query for search and top_k
    Query:str
    top_k: int=3

class QueryResponse(BaseModel):# output for user query
    documents:DocumentResponse
    confidence:float