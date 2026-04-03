# SPEC: TODO List API

**Escrito por:** ARCHIMEDES 📐
**Fecha:** 2026-04-03
**Status:** Aprobado para implementación

---

## 📋 Resumen Ejecutivo

API REST para gestionar lista de TODOs. Stack: Python FastAPI + SQLAlchemy. Tests con pytest, coverage > 80%.

---

## 🎯 Endpoints

### GET /todos
**Descripción:** Obtener lista de todos los TODOs

**Request:**
```
GET /todos
```

**Response (200 OK):**
```json
{
  "todos": [
    {
      "id": 1,
      "title": "Learn FastAPI",
      "description": "Complete FastAPI tutorial",
      "completed": false,
      "created_at": "2026-04-03T10:00:00Z"
    }
  ]
}
```

---

### POST /todos
**Descripción:** Crear nuevo TODO

**Request:**
```json
{
  "title": "Learn FastAPI",
  "description": "Complete FastAPI tutorial"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "title": "Learn FastAPI",
  "description": "Complete FastAPI tutorial",
  "completed": false,
  "created_at": "2026-04-03T10:00:00Z"
}
```

---

### GET /todos/:id
**Descripción:** Obtener un TODO por ID

**Request:**
```
GET /todos/1
```

**Response (200 OK):**
```json
{
  "id": 1,
  "title": "Learn FastAPI",
  "description": "Complete FastAPI tutorial",
  "completed": false,
  "created_at": "2026-04-03T10:00:00Z"
}
```

**Response (404 Not Found):**
```json
{"error": "TODO not found"}
```

---

### PUT /todos/:id
**Descripción:** Actualizar TODO

**Request:**
```json
{
  "title": "Learn FastAPI Advanced",
  "description": "Complete advanced FastAPI",
  "completed": true
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "title": "Learn FastAPI Advanced",
  "description": "Complete advanced FastAPI",
  "completed": true,
  "created_at": "2026-04-03T10:00:00Z"
}
```

---

### DELETE /todos/:id
**Descripción:** Eliminar TODO

**Request:**
```
DELETE /todos/1
```

**Response (204 No Content)**

**Response (404 Not Found):**
```json
{"error": "TODO not found"}
```

---

## 🏗️ Arquitectura

### Stack
- **Framework:** FastAPI
- **Database:** SQLite (para testing)
- **ORM:** SQLAlchemy
- **Testing:** pytest
- **Validation:** Pydantic

### Project Structure
```
src/
├── __init__.py
├── main.py           # Entry point
├── models.py         # SQLAlchemy models
├── schemas.py        # Pydantic schemas
└── database.py       # DB config

tests/
├── __init__.py
├── test_todos.py     # Test cases
└── conftest.py       # pytest fixtures
```

---

## 📝 Models

### TODO Model
```python
class TODO(Base):
    __tablename__ = "todos"
    
    id: int (Primary Key)
    title: str (required, max 255)
    description: str (optional, max 1000)
    completed: bool (default: False)
    created_at: datetime (auto)
    updated_at: datetime (auto)
```

### TODO Schema (Pydantic)
```python
class TODOBase(BaseModel):
    title: str
    description: Optional[str] = None

class TODOCreate(TODOBase):
    pass

class TODO(TODOBase):
    id: int
    completed: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
```

---

## ✅ Test Requirements

**Coverage:** Mínimo 80%

### Test Cases
1. GET /todos (lista vacía)
2. POST /todos (crear exitoso)
3. POST /todos (validación fallida)
4. GET /todos/:id (existente)
5. GET /todos/:id (no existente)
6. PUT /todos/:id (actualizar exitoso)
7. PUT /todos/:id (no existente)
8. DELETE /todos/:id (exitoso)
9. DELETE /todos/:id (no existente)
10. Edge cases (strings largos, caracteres especiales, etc)

---

## 🔐 Seguridad

- Validar todas las entradas con Pydantic
- SQLAlchemy previene SQL injection automáticamente
- Sanitizar strings de entrada
- Error messages no revelan estructura interna

---

## 📊 Performance

- Respuesta < 100ms para GET /todos
- Respuesta < 200ms para POST/PUT/DELETE

---

## 🚀 Deployment

- Imagen Docker
- Requirements.txt con todas las dependencias
- Migrations lista para ejecutar

---

**Spec aprobada. Listo para PYTHAGORAS** ✅
