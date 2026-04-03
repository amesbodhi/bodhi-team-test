"""
TODO List API - FastAPI Implementation
Implemented by: PYTHAGORAS
"""
from fastapi import FastAPI, HTTPException, status
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from typing import List, Optional
import os

from .models import Base, TODO
from .schemas import TODOCreate, TODOUpdate, TODOResponse
from .database import get_db

# Initialize FastAPI
app = FastAPI(
    title="TODO List API",
    description="Simple TODO management API",
    version="1.0.0"
)

# Initialize Database
DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@app.on_event("startup")
async def startup():
    """Initialize database on startup"""
    Base.metadata.create_all(bind=engine)


@app.get("/", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "TODO API is running"}


@app.get("/todos", response_model=dict, tags=["TODOs"])
async def list_todos(db: Session = next(get_db())):
    """Get all TODOs"""
    todos = db.query(TODO).all()
    return {"todos": [TODOResponse.from_orm(todo).dict() for todo in todos]}


@app.post("/todos", response_model=TODOResponse, status_code=status.HTTP_201_CREATED, tags=["TODOs"])
async def create_todo(todo: TODOCreate, db: Session = next(get_db())):
    """Create a new TODO"""
    db_todo = TODO(
        title=todo.title,
        description=todo.description,
        completed=False,
        created_at=datetime.now()
    )
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return TODOResponse.from_orm(db_todo)


@app.get("/todos/{todo_id}", response_model=TODOResponse, tags=["TODOs"])
async def get_todo(todo_id: int, db: Session = next(get_db())):
    """Get a TODO by ID"""
    todo = db.query(TODO).filter(TODO.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="TODO not found")
    return TODOResponse.from_orm(todo)


@app.put("/todos/{todo_id}", response_model=TODOResponse, tags=["TODOs"])
async def update_todo(todo_id: int, todo_update: TODOUpdate, db: Session = next(get_db())):
    """Update a TODO"""
    todo = db.query(TODO).filter(TODO.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="TODO not found")
    
    if todo_update.title:
        todo.title = todo_update.title
    if todo_update.description is not None:
        todo.description = todo_update.description
    if todo_update.completed is not None:
        todo.completed = todo_update.completed
    
    todo.updated_at = datetime.now()
    db.commit()
    db.refresh(todo)
    return TODOResponse.from_orm(todo)


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["TODOs"])
async def delete_todo(todo_id: int, db: Session = next(get_db())):
    """Delete a TODO"""
    todo = db.query(TODO).filter(TODO.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="TODO not found")
    
    db.delete(todo)
    db.commit()
    return None
