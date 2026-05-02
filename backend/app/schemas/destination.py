from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class DestinationBase(BaseModel):
    name: str = Field(..., max_length=100)
    name_en: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    brief: Optional[str] = Field(None, max_length=500)
    cover_image: Optional[str] = None
    images: Optional[List[str]] = None
    country: Optional[str] = Field(None, max_length=50)
    province: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=50)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    best_time: Optional[str] = Field(None, max_length=200)
    suggested_days: Optional[int] = None
    average_budget: Optional[int] = None
    category: Optional[str] = Field(None, max_length=50)
    tags: Optional[List[str]] = None


class DestinationCreate(DestinationBase):
    pass


class DestinationUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    name_en: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    brief: Optional[str] = Field(None, max_length=500)
    cover_image: Optional[str] = None
    images: Optional[List[str]] = None
    country: Optional[str] = Field(None, max_length=50)
    province: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=50)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    best_time: Optional[str] = Field(None, max_length=200)
    suggested_days: Optional[int] = None
    average_budget: Optional[int] = None
    category: Optional[str] = Field(None, max_length=50)
    tags: Optional[List[str]] = None
    is_active: Optional[bool] = None
    is_recommended: Optional[bool] = None


class DestinationResponse(DestinationBase):
    id: int
    rating: float = 0.0
    view_count: int = 0
    is_active: bool = True
    is_recommended: bool = False
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DestinationListResponse(BaseModel):
    items: List[DestinationResponse]
    total: int
    page: int
    page_size: int
