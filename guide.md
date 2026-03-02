# 🚀 FastAPI 4-Hour Internship-Ready Roadmap
### Enterprise IT Focus | CRUD + PostgreSQL + Schemas + DI + Connected RAG

---

## 📁 Final Project Structure (Build toward this)

```
fastapi_app/
│
├── main.py
│
├── core/
│   ├── config.py
│   └── database.py
│
├── models/
│   ├── item.py
│   └── document.py
│
├── schemas/
│   ├── item.py
│   └── document.py
│
├── crud/
│   └── item.py
│
├── routers/
│   ├── items.py
│   └── rag.py
│
├── rag/
│   ├── embedder.py
│   ├── retriever.py
│   └── service.py
│
├── dependencies.py
├── requirements.txt
└── .env
```

---

## 🏗️ What Are We Building?

A **Document Intelligence API** — an Enterprise-grade REST API that:

1. Manages **Items** (any business entity) with full CRUD backed by PostgreSQL
2. Accepts **Documents** (text content with optional metadata), persists them to PostgreSQL, and simultaneously indexes them as embeddings in a vector store
3. Answers **semantic queries** by finding the most relevant documents via cosine similarity, then fetching their full metadata from PostgreSQL

The key architectural principle: **PostgreSQL is the source of truth. The vector store is the search index.** They are always in sync — a document doesn't exist in the vector store unless it's in the database first.

```
POST /rag/ingest
        │
        ├──► PostgreSQL (documents table) — persistent, survives restarts
        │         stores: id, content, source, created_at
        │
        └──► Vector Store (in-memory) — keyed by PostgreSQL ID
                  stores: embeddings ↔ db_id mapping

POST /rag/query
        │
        ├──► Vector Store — cosine similarity → returns [db_id, score]
        │
        └──► PostgreSQL — fetch full document by db_id → enriched response
```

---

## ⏱️ BLOCK 1 — Setup + App Skeleton (0:00–0:35)

### What to install
```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic pydantic-settings python-dotenv sentence-transformers numpy
```

### Files to create

**`requirements.txt`**
```
fastapi
uvicorn[standard]
sqlalchemy
psycopg2-binary
pydantic
pydantic-settings
python-dotenv
sentence-transformers
numpy
```

**`.env`**
```
DATABASE_URL=postgresql://username:password@localhost:5432/your_db_name
APP_NAME=Document Intelligence API
DEBUG=False
```

**`core/config.py`**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    APP_NAME: str = "Document Intelligence API"
    DEBUG: bool = False

    class Config:
        env_file = ".env"

settings = Settings()
```

**`main.py`** (skeleton — you'll grow this each block)
```python
from fastapi import FastAPI
from core.config import settings

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
```

**Run it:**
```bash
uvicorn main:app --reload
```
Then open: `http://localhost:8000/docs`

### Concepts to understand
- `FastAPI()` creates the app instance
- `pydantic-settings` reads `.env` into a typed `Settings` class — Enterprise-standard config management
- `include_router()` plugs in modular route groups (used from Block 3 onwards)
- `--reload` restarts on file save
- `/docs` is auto-generated Swagger UI from your type hints

### Common mistakes to avoid
- ❌ Don't hardcode secrets or DB URLs in Python files — always use `.env`
- ❌ Don't put config logic in `main.py` — that's what `core/config.py` is for

### ✅ Checkpoint
- Can you open `/docs` in the browser?
- Can you hit `/health` and get `{"status": "ok", "app": "Document Intelligence API"}`?

### 🎤 Interview answers you can give after this block
> "FastAPI auto-generates OpenAPI documentation from type hints. Config is managed via pydantic-settings which reads `.env` files and validates types at startup — a missing `DATABASE_URL` crashes loudly on boot, not silently at runtime."

---

## ⏱️ BLOCK 2 — PostgreSQL + SQLAlchemy Models (0:35–1:15)

### What to build
PostgreSQL connection via SQLAlchemy ORM. Two tables: `items` and `documents`.

### PostgreSQL setup (if not done yet)
```bash
# Mac
brew install postgresql && brew services start postgresql

# Ubuntu/Debian
sudo apt install postgresql && sudo systemctl start postgresql

# Create the database
psql -U postgres
CREATE DATABASE your_db_name;
\q
```

### Files to create

**`core/database.py`**
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from core.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
```

**`models/item.py`**
```python
from sqlalchemy import Column, Integer, String, Float, Boolean
from core.database import Base

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)
```

**`models/document.py`**
```python
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from core.database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(String, nullable=False)
    source = Column(String, nullable=True)   # e.g. filename, URL, system name
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

**Update `main.py` — register models and create tables:**
```python
from fastapi import FastAPI
from core.config import settings
from core.database import engine, Base
from models import item, document  # import both so SQLAlchemy sees them

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
```

### Concepts to understand
- `Base` tracks all ORM models — every model that inherits from it gets registered
- `SessionLocal` is a session factory — each request gets its own isolated session
- `server_default=func.now()` sets `created_at` at the DB level, not the app level — more reliable
- `Base.metadata.create_all()` creates missing tables on startup — safe to call every time

### Common mistakes to avoid
- ❌ Don't forget to import both models in `main.py` — SQLAlchemy won't create unregistered tables
- ❌ Don't use `autocommit=True` — always commit explicitly
- ❌ Don't use `connect_args={"check_same_thread": False}` — that's SQLite-only

### ✅ Checkpoint
```bash
psql -U postgres -d your_db_name
\dt
# should show: items, documents
```

### 🎤 Interview answers you can give after this block
> "I use SQLAlchemy ORM to decouple the database layer from business logic. Switching from SQLite to PostgreSQL is one line — just the connection string. Everything else stays identical."

---

## ⏱️ BLOCK 3 — Pydantic Schemas + CRUD Layer (1:15–2:00)

### What to build
Pydantic schemas for Items and Documents. A `crud/` layer that owns all DB logic. Thin routers that only handle HTTP.

### Files to create

**`schemas/item.py`**
```python
from pydantic import BaseModel, Field
from typing import Optional

class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    is_active: bool = True

class ItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    is_active: Optional[bool] = None

class ItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float
    is_active: bool

    class Config:
        from_attributes = True
```

**`schemas/document.py`**
```python
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DocumentCreate(BaseModel):
    content: str
    source: Optional[str] = None

class DocumentResponse(BaseModel):
    id: int
    content: str
    source: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class IngestRequest(BaseModel):
    documents: list[DocumentCreate]

class QueryRequest(BaseModel):
    query: str
    top_k: int = 3

class RetrievedDocument(BaseModel):
    document: DocumentResponse
    score: float
```

**`dependencies.py`**
```python
from core.database import SessionLocal

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**`crud/item.py`**
```python
from sqlalchemy.orm import Session
from models.item import Item
from schemas.item import ItemCreate, ItemUpdate

def get_item(db: Session, item_id: int):
    return db.query(Item).filter(Item.id == item_id).first()

def get_items(db: Session, skip: int = 0, limit: int = 10):
    return db.query(Item).offset(skip).limit(limit).all()

def create_item(db: Session, item: ItemCreate):
    existing = db.query(Item).filter(Item.name == item.name).first()
    if existing:
        return None
    db_item = Item(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def update_item(db: Session, item_id: int, item_data: ItemUpdate):
    item = get_item(db, item_id)
    if not item:
        return None
    for key, value in item_data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item

def delete_item(db: Session, item_id: int):
    item = get_item(db, item_id)
    if not item:
        return False
    db.delete(item)
    db.commit()
    return True
```

**`routers/items.py`**
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from dependencies import get_db
from schemas.item import ItemCreate, ItemUpdate, ItemResponse
import crud.item as crud

router = APIRouter()

@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    result = crud.create_item(db, item)
    if not result:
        raise HTTPException(status_code=400, detail=f"Item '{item.name}' already exists")
    return result

@router.get("/", response_model=List[ItemResponse])
def get_items(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return crud.get_items(db, skip=skip, limit=limit)

@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.put("/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item_data: ItemUpdate, db: Session = Depends(get_db)):
    item = crud.update_item(db, item_id, item_data)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    if not crud.delete_item(db, item_id):
        raise HTTPException(status_code=404, detail="Item not found")
```

**Update `main.py`:**
```python
from fastapi import FastAPI
from core.config import settings
from core.database import engine, Base
from models import item, document
from routers import items

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

app.include_router(items.router, prefix="/items", tags=["Items"])

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
```

### Concepts to understand
- **3-schema pattern**: `Create` (input), `Update` (partial input), `Response` (output) — Enterprise standard
- `from_attributes = True` lets Pydantic read SQLAlchemy ORM objects directly
- `exclude_unset=True` — only fields actually sent are updated, true PATCH behavior
- `Depends(get_db)` injects the session; `yield` guarantees it closes even on exception
- CRUD layer owns all DB logic — routers never call `db.query()` directly

### Common mistakes to avoid
- ❌ Don't return ORM objects directly — always use `response_model`
- ❌ Don't put DB queries in routers — that belongs in `crud/`
- ❌ Don't use the same schema for create and response

### ✅ Checkpoint
Open `/docs` and test:
1. `POST /items/` — create an item
2. `GET /items/` — list all
3. `GET /items/1` — get by ID
4. `PUT /items/1` — update name only, confirm other fields unchanged
5. `DELETE /items/1` — delete
6. `GET /items/1` — confirm 404

### 🎤 Interview answers you can give after this block
> "Routers handle HTTP — status codes, request parsing, error responses. CRUD handles DB logic. Nothing bleeds across. If I swap PostgreSQL for MongoDB tomorrow, I only touch `crud/` and `models/` — routers and schemas are untouched."

---

## ⏱️ BLOCK 4 — Error Handling + HTTP Best Practices (2:00–2:30)

### What to build
Global exception handlers. Consistent error envelope across the whole API.

### Update `main.py`
```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from core.config import settings
from core.database import engine, Base
from models import item, document
from routers import items

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": "Validation failed", "details": exc.errors()}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

app.include_router(items.router, prefix="/items", tags=["Items"])

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
```

### HTTP Status Code cheatsheet (memorize these)
| Code | When to use |
|------|-------------|
| 200 | GET / PUT success |
| 201 | POST — resource created |
| 204 | DELETE success — no body |
| 400 | Business logic failure (duplicate, invalid state) |
| 404 | Resource not found |
| 422 | Input validation failure — FastAPI default |
| 500 | Unexpected server error |

### Concepts to understand
- `@app.exception_handler` intercepts errors globally — define the shape once, applies everywhere
- Never expose raw exception messages or stack traces to clients — security risk
- 400 vs 422: 422 is Pydantic catching type errors; 400 is your business rules catching logical errors

### Common mistakes to avoid
- ❌ Don't return 200 for errors
- ❌ Don't leak `str(exc)` in production responses — log it server-side
- ❌ Don't use 400 for "not found" — that's 404

### ✅ Checkpoint
- `POST /items/` with `price: -5` — clean 422?
- `GET /items/999` — 404?
- Create two items with same name — 400?

### 🎤 Interview answers you can give after this block
> "I use FastAPI's global exception handlers to standardize the error envelope — every error looks the same to the client regardless of where it was raised. Stack traces never reach the client; they go to server logs only."

---

## ⏱️ BLOCK 5 — Connected RAG Module (2:30–3:30)

### What to build
A RAG pipeline where **PostgreSQL is the source of truth** and the **vector store is the search index**, permanently linked by document ID.

Flow:
- **Ingest**: save document to PostgreSQL → get back a real DB ID → embed the text → store embedding keyed by that ID
- **Query**: embed the query → find closest vector → get DB ID → fetch full document from PostgreSQL

### Files to create

**`rag/embedder.py`** — pure embedding logic
```python
from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_texts(texts: list[str]) -> np.ndarray:
    """Convert a list of strings to a matrix of embeddings."""
    return model.encode(texts, normalize_embeddings=True)

def embed_query(query: str) -> np.ndarray:
    """Embed a single query string."""
    return model.encode([query], normalize_embeddings=True)[0]
```

**`rag/retriever.py`** — vector store keyed by PostgreSQL IDs
```python
import numpy as np
from rag.embedder import embed_texts, embed_query

class DocumentStore:
    def __init__(self):
        self.db_ids: list[int] = []          # PostgreSQL IDs — parallel to embeddings
        self.embeddings: np.ndarray | None = None

    def add(self, db_ids: list[int], texts: list[str]):
        """Add new documents. db_ids must match texts 1-to-1."""
        self.db_ids.extend(db_ids)
        new_embeddings = embed_texts(texts)
        if self.embeddings is None:
            self.embeddings = new_embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, new_embeddings])

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """Return top-K PostgreSQL IDs ranked by similarity to query."""
        if not self.db_ids:
            return []
        scores = self.embeddings @ embed_query(query)
        top_indices = np.argsort(scores)[::-1][:top_k]
        return [
            {"db_id": self.db_ids[i], "score": float(scores[i])}
            for i in top_indices
        ]

# Singleton — one shared store for the lifetime of the process
store = DocumentStore()
```

**`rag/service.py`** — orchestrates PostgreSQL + vector store together
```python
from sqlalchemy.orm import Session
from models.document import Document
from schemas.document import DocumentCreate
from rag.retriever import store

def ingest(db: Session, documents: list[DocumentCreate]) -> dict:
    # Step 1: Persist to PostgreSQL — get real IDs back
    db_docs = [Document(content=doc.content, source=doc.source) for doc in documents]
    db.add_all(db_docs)
    db.commit()
    for doc in db_docs:
        db.refresh(doc)

    # Step 2: Embed and index — keyed by the PostgreSQL IDs
    store.add(
        db_ids=[doc.id for doc in db_docs],
        texts=[doc.content for doc in db_docs]
    )

    return {
        "ingested": len(db_docs),
        "total_in_db": db.query(Document).count()
    }

def query(db: Session, query_text: str, top_k: int = 3) -> dict:
    # Step 1: Find closest vectors → returns db_ids + scores
    results = store.search(query_text, top_k=top_k)

    # Step 2: Fetch full document records from PostgreSQL by ID
    enriched = []
    for r in results:
        doc = db.query(Document).filter(Document.id == r["db_id"]).first()
        if doc:
            enriched.append({"document": doc, "score": r["score"]})

    return {"query": query_text, "results": enriched}
```

**`routers/rag.py`**
```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from dependencies import get_db
from schemas.document import IngestRequest, QueryRequest, RetrievedDocument
from rag import service
from typing import List

router = APIRouter()

@router.post("/ingest")
def ingest_documents(request: IngestRequest, db: Session = Depends(get_db)):
    return service.ingest(db, request.documents)

@router.post("/query", response_model=dict)
def query_documents(request: QueryRequest, db: Session = Depends(get_db)):
    return service.query(db, request.query, request.top_k)
```

**Final `main.py`:**
```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from core.config import settings
from core.database import engine, Base
from models import item, document
from routers import items, rag

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": "Validation failed", "details": exc.errors()}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

app.include_router(items.router, prefix="/items", tags=["Items"])
app.include_router(rag.router, prefix="/rag", tags=["RAG"])

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
```

### Test the full connected pipeline via `/docs`

**Step 1 — `POST /rag/ingest`:**
```json
{
  "documents": [
    {"content": "FastAPI is a modern Python web framework for building APIs.", "source": "docs"},
    {"content": "SQLAlchemy provides ORM capabilities for Python applications.", "source": "docs"},
    {"content": "Pydantic validates data using Python type annotations.", "source": "docs"},
    {"content": "Uvicorn is an ASGI server used to run FastAPI applications.", "source": "docs"},
    {"content": "RAG stands for Retrieval-Augmented Generation.", "source": "ml-glossary"}
  ]
}
```

**Step 2 — verify they're in PostgreSQL:**
```bash
psql -U postgres -d your_db_name
SELECT id, source, LEFT(content, 50) FROM documents;
# should show 5 rows with real IDs
```

**Step 3 — `POST /rag/query`:**
```json
{"query": "What validates data in Python?", "top_k": 2}
```

Expected response shape:
```json
{
  "query": "What validates data in Python?",
  "results": [
    {
      "document": {
        "id": 3,
        "content": "Pydantic validates data using Python type annotations.",
        "source": "docs",
        "created_at": "2024-01-01T00:00:00Z"
      },
      "score": 0.91
    }
  ]
}
```

### Concepts to understand
- **PostgreSQL is source of truth**: documents are persisted first, embeddings are derived from them
- **Vector store is a search index**: it stores nothing except embeddings + DB IDs — just enough to find the right record
- **The link is the DB ID**: every embedding in the vector store maps back to exactly one row in PostgreSQL
- **Cosine similarity**: normalized dot product — embeddings are pre-normalized so `@` (matrix multiply) gives similarity directly
- **Singleton store**: one `DocumentStore` per process — safe because Python's GIL and FastAPI's sequential request handling prevent race conditions in single-worker deployments

### Known limitation to flag in interviews
The vector store is in-memory — a server restart loses all embeddings. The production fix:

**Option A — Re-index on startup:**
```python
# In main.py, after Base.metadata.create_all()
from rag.retriever import store
from core.database import SessionLocal
from models.document import Document

def reindex_on_startup():
    db = SessionLocal()
    docs = db.query(Document).all()
    if docs:
        store.add(
            db_ids=[d.id for d in docs],
            texts=[d.content for d in docs]
        )
    db.close()

reindex_on_startup()
```

**Option B (production) — Use pgvector:**
```bash
# Store vectors directly in PostgreSQL — single source of truth for everything
pip install pgvector
# vectors become a column in the documents table
# no separate vector store needed at all
```

### ✅ Checkpoint
- Does ingest return a count that matches what's in the DB?
- Does the Pydantic document score highest for "validates data"?
- Does the query response include `id`, `source`, and `created_at` from PostgreSQL?
- What happens if you query before ingesting? (returns empty results, no crash)
- Restart the server and query — do results disappear? (yes — this is the known limitation)

### 🎤 Interview answers you can give after this block
> "PostgreSQL is the source of truth for documents — content, metadata, timestamps. The vector store is purely a search index keyed by PostgreSQL IDs. On ingest, we write to the DB first to get a real ID, then index the embedding against that ID. On query, we search vectors to get IDs, then fetch full records from PostgreSQL. The two layers are always in sync because nothing enters the vector store without a DB commit first."

> "The current limitation is that the vector store is in-memory — a restart requires re-indexing. In production I'd either reload all documents from PostgreSQL on startup, or use pgvector to store embeddings directly as a column in the documents table, eliminating the separate store entirely."

---

## ⏱️ BLOCK 6 — Polish + Interview Prep (3:30–4:00)

### Quick production upgrades to know (not to build tonight, but to mention)

**Async database (production pattern):**
```python
pip install asyncpg sqlalchemy[asyncio]
engine = create_async_engine(settings.DATABASE_URL)
```

**JWT auth (show you know the pattern):**
```python
from fastapi.security import OAuth2PasswordBearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: str = Depends(oauth2_scheme)):
    # decode JWT, return user
    ...

@router.get("/secure")
def secure_route(user = Depends(get_current_user)):
    ...
```

**pgvector — eliminate the separate vector store:**
```bash
pip install pgvector
```
```python
# documents table gains a vector column
from pgvector.sqlalchemy import Vector

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    content = Column(String)
    source = Column(String)
    embedding = Column(Vector(384))  # 384 dims for all-MiniLM-L6-v2
    created_at = Column(DateTime, server_default=func.now())

# Query becomes pure SQL — no separate retriever class needed
docs = db.query(Document).order_by(Document.embedding.cosine_distance(query_vec)).limit(top_k).all()
```

---

## 🎤 Master Interview Q&A

| Question | Your Answer |
|----------|-------------|
| Why FastAPI over Flask? | Type hints, auto validation, async-native, auto Swagger docs, faster performance |
| What is Pydantic? | Data validation library. Schemas define input/output contracts and validate on every request |
| What is dependency injection in FastAPI? | `Depends()` — inject shared resources (DB, auth, config) into routes. Keeps code clean and testable |
| How do you handle DB sessions? | `yield` in `get_db()` — session opens, request runs, closes in `finally` even on exception |
| What is an ORM? | Maps Python classes to DB tables. SQLAlchemy lets you write Python instead of raw SQL |
| Why separate CRUD from routers? | Routers handle HTTP. CRUD handles DB logic. Swap the database — only touch `crud/` and `models/` |
| Why three schemas (Create/Update/Response)? | Create controls input. Update allows partial edits. Response controls output. Prevents over-posting and data leaks |
| How does RAG work? | Embed documents → store vectors → embed query → cosine similarity → top-K IDs → fetch from DB → pass to LLM |
| How are PostgreSQL and the vector store connected? | PostgreSQL stores documents and issues IDs. Vector store indexes embeddings keyed by those IDs. Query returns IDs, we fetch full records from PostgreSQL |
| What's the limitation of your current RAG setup? | Vector store is in-memory — restarts lose embeddings. Fix: re-index from PostgreSQL on startup, or use pgvector to store embeddings as a DB column |
| How would you secure this API? | JWT via OAuth2, `Depends(get_current_user)` on protected routes, HTTPS, rate limiting middleware |
| How would you scale this? | Async SQLAlchemy, connection pooling, pgvector for persistent vector search, Docker + load balancer |
| Why `pydantic-settings` for config? | Type-safe config from `.env`. Missing values crash at startup, not at runtime. Clean separation of config from code |

---

## ✅ Final Self-Test (Do this before sleeping)

1. From scratch, can you recreate the full folder structure from memory?
2. Can you explain the difference between an ORM model and a Pydantic schema?
3. Can you explain what `Depends(get_db)` does line by line, including what `yield` does?
4. Can you trace a `POST /items/` request: HTTP → router → schema validation → CRUD → ORM → DB → response?
5. Can you trace a `POST /rag/ingest` request: HTTP → router → service → PostgreSQL → vector store?
6. Can you trace a `POST /rag/query` request: HTTP → router → service → vector store → PostgreSQL → response?
7. Can you explain why the vector store is keyed by PostgreSQL IDs and not by text?
8. Can you explain RAG in 3 sentences to a non-technical manager?

**If yes to all 8 → you are internship-ready. 🎯**