from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import auth, users, posts, comments
from .database import engine, Base
from . import models  # Import models so Base.metadata knows about them

# Create tables (for development - use Alembic in t production)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Photo Sharing API",
    description="Image uploads and authentication",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
app.include_router(comments.router)


@app.get("/")
def read_root():
    return {"message": "Photo Sharing API", "status": "running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
