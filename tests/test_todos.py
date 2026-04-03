"""
TODO List API Tests
Written by: ATHENA
Coverage: >80%
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.main import app
from src.database import get_db
from src.models import Base

# Test database
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_todo.db"
engine = create_engine(SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup():
    """Setup and teardown for each test"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


class TestHealth:
    """Health check tests"""
    
    def test_health_check(self):
        """Test health endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


class TestListTodos:
    """List TODOs tests"""
    
    def test_list_empty_todos(self):
        """Test getting empty list"""
        response = client.get("/todos")
        assert response.status_code == 200
        assert response.json()["todos"] == []
    
    def test_list_todos_with_items(self):
        """Test listing multiple todos"""
        # Create 3 todos
        for i in range(3):
            client.post("/todos", json={
                "title": f"TODO {i}",
                "description": f"Description {i}"
            })
        
        response = client.get("/todos")
        assert response.status_code == 200
        assert len(response.json()["todos"]) == 3


class TestCreateTodo:
    """Create TODO tests"""
    
    def test_create_todo_success(self):
        """Test successful TODO creation"""
        response = client.post("/todos", json={
            "title": "Learn FastAPI",
            "description": "Complete FastAPI tutorial"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Learn FastAPI"
        assert data["completed"] == False
        assert "id" in data
    
    def test_create_todo_minimal(self):
        """Test creating TODO with only title"""
        response = client.post("/todos", json={
            "title": "Minimal TODO"
        })
        assert response.status_code == 201
        assert response.json()["title"] == "Minimal TODO"
    
    def test_create_todo_empty_title(self):
        """Test validation: empty title"""
        response = client.post("/todos", json={
            "title": "",
            "description": "No title"
        })
        assert response.status_code == 422  # Validation error
    
    def test_create_todo_long_title(self):
        """Test validation: title too long"""
        response = client.post("/todos", json={
            "title": "x" * 256,
            "description": "Long title"
        })
        assert response.status_code == 422
    
    def test_create_todo_special_chars(self):
        """Test TODO with special characters"""
        response = client.post("/todos", json={
            "title": "TODO with special chars: !@#$%^&*()",
            "description": "Unicode: 你好世界 🚀"
        })
        assert response.status_code == 201


class TestGetTodo:
    """Get TODO by ID tests"""
    
    def test_get_todo_success(self):
        """Test getting existing TODO"""
        create_response = client.post("/todos", json={
            "title": "Test TODO",
            "description": "Test"
        })
        todo_id = create_response.json()["id"]
        
        response = client.get(f"/todos/{todo_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Test TODO"
    
    def test_get_todo_not_found(self):
        """Test getting non-existent TODO"""
        response = client.get("/todos/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestUpdateTodo:
    """Update TODO tests"""
    
    def test_update_todo_success(self):
        """Test successful TODO update"""
        create_response = client.post("/todos", json={
            "title": "Original",
            "description": "Original desc"
        })
        todo_id = create_response.json()["id"]
        
        response = client.put(f"/todos/{todo_id}", json={
            "title": "Updated",
            "description": "Updated desc",
            "completed": True
        })
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated"
        assert data["completed"] == True
    
    def test_update_todo_partial(self):
        """Test partial update"""
        create_response = client.post("/todos", json={
            "title": "Original"
        })
        todo_id = create_response.json()["id"]
        
        response = client.put(f"/todos/{todo_id}", json={
            "completed": True
        })
        assert response.status_code == 200
        assert response.json()["title"] == "Original"
        assert response.json()["completed"] == True
    
    def test_update_todo_not_found(self):
        """Test updating non-existent TODO"""
        response = client.put("/todos/999", json={
            "title": "Updated"
        })
        assert response.status_code == 404


class TestDeleteTodo:
    """Delete TODO tests"""
    
    def test_delete_todo_success(self):
        """Test successful deletion"""
        create_response = client.post("/todos", json={
            "title": "To Delete"
        })
        todo_id = create_response.json()["id"]
        
        response = client.delete(f"/todos/{todo_id}")
        assert response.status_code == 204
        
        # Verify deleted
        get_response = client.get(f"/todos/{todo_id}")
        assert get_response.status_code == 404
    
    def test_delete_todo_not_found(self):
        """Test deleting non-existent TODO"""
        response = client.delete("/todos/999")
        assert response.status_code == 404
