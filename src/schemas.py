"""
Pydantic Schemas for validation
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TODOBase(BaseModel):
    """Base TODO schema"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)


class TODOCreate(TODOBase):
    """Schema for creating TODO"""
    pass


class TODOUpdate(BaseModel):
    """Schema for updating TODO"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    completed: Optional[bool] = None


class TODOResponse(TODOBase):
    """Schema for TODO response"""
    id: int
    completed: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
