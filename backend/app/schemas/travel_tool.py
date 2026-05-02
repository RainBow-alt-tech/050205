from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field


class TravelPlanBase(BaseModel):
    title: str = Field(..., max_length=200)
    destination: Optional[str] = Field(None, max_length=100)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    plan_data: Optional[str] = None
    notes: Optional[str] = None
    is_public: bool = False


class TravelPlanCreate(TravelPlanBase):
    pass


class TravelPlanUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    destination: Optional[str] = Field(None, max_length=100)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    plan_data: Optional[str] = None
    notes: Optional[str] = None
    is_public: Optional[bool] = None


class TravelPlanResponse(TravelPlanBase):
    id: int
    user_id: int
    total_budget: float = 0.0
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BudgetItemBase(BaseModel):
    category: str = Field(..., max_length=50)
    description: Optional[str] = Field(None, max_length=200)
    amount: float = 0.0
    date: Optional[date] = None


class BudgetItemCreate(BudgetItemBase):
    travel_plan_id: int


class BudgetItemResponse(BudgetItemBase):
    id: int
    travel_plan_id: int
    created_at: datetime

    class Config:
        from_attributes = True
