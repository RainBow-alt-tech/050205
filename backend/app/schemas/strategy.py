from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class StrategyBase(BaseModel):
    title: str = Field(..., max_length=200)
    brief: Optional[str] = Field(None, max_length=500)
    content: str
    cover_image: Optional[str] = None
    destination_id: Optional[int] = None
    days: Optional[int] = None
    budget: Optional[int] = None
    travel_type: Optional[str] = Field(None, max_length=50)
    difficulty: int = 1
    is_public: bool = True
    tags: Optional[List[str]] = None


class StrategyCreate(StrategyBase):
    pass


class StrategyUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    brief: Optional[str] = Field(None, max_length=500)
    content: Optional[str] = None
    cover_image: Optional[str] = None
    destination_id: Optional[int] = None
    days: Optional[int] = None
    budget: Optional[int] = None
    travel_type: Optional[str] = Field(None, max_length=50)
    difficulty: Optional[int] = None
    is_public: Optional[bool] = None
    tags: Optional[List[str]] = None


class StrategyImageCreate(BaseModel):
    image_url: str
    description: Optional[str] = None
    sort_order: int = 0


class StrategyResponse(StrategyBase):
    id: int
    user_id: int
    is_approved: bool = False
    status: str = "draft"
    view_count: int = 0
    like_count: int = 0
    favorite_count: int = 0
    comment_count: int = 0
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class StrategyListResponse(BaseModel):
    items: List[StrategyResponse]
    total: int
    page: int
    page_size: int
