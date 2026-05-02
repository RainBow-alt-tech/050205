from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.travel_tool import TravelPlan, BudgetItem
from app.schemas.travel_tool import (
    TravelPlanCreate, TravelPlanUpdate, TravelPlanResponse,
    BudgetItemCreate, BudgetItemResponse
)

router = APIRouter(prefix="/travel-tools", tags=["出行工具"])


@router.get("/plans")
async def get_my_plans(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(TravelPlan).where(TravelPlan.user_id == current_user.id)
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(TravelPlan.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    plans = result.scalars().all()
    
    return {
        "items": [TravelPlanResponse.model_validate(p) for p in plans],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/plans/{plan_id}", response_model=TravelPlanResponse)
async def get_plan(
    plan_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(TravelPlan).where(TravelPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程计划不存在"
        )
    
    if plan.user_id != current_user.id and not plan.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限查看此行程计划"
        )
    
    return TravelPlanResponse.model_validate(plan)


@router.post("/plans", response_model=TravelPlanResponse)
async def create_plan(
    plan_data: TravelPlanCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    new_plan = TravelPlan(
        **plan_data.model_dump(),
        user_id=current_user.id
    )
    
    db.add(new_plan)
    await db.commit()
    await db.refresh(new_plan)
    
    return TravelPlanResponse.model_validate(new_plan)


@router.put("/plans/{plan_id}", response_model=TravelPlanResponse)
async def update_plan(
    plan_id: int,
    update_data: TravelPlanUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(TravelPlan).where(TravelPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程计划不存在"
        )
    
    if plan.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限修改此行程计划"
        )
    
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(plan, key, value)
    
    await db.commit()
    await db.refresh(plan)
    
    return TravelPlanResponse.model_validate(plan)


@router.delete("/plans/{plan_id}")
async def delete_plan(
    plan_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(TravelPlan).where(TravelPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程计划不存在"
        )
    
    if plan.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限删除此行程计划"
        )
    
    await db.delete(plan)
    await db.commit()
    
    return {"message": "删除成功"}


@router.post("/budget-items", response_model=BudgetItemResponse)
async def create_budget_item(
    item_data: BudgetItemCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    plan_result = await db.execute(
        select(TravelPlan).where(TravelPlan.id == item_data.travel_plan_id)
    )
    plan = plan_result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程计划不存在"
        )
    
    if plan.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限修改此行程计划"
        )
    
    new_item = BudgetItem(**item_data.model_dump())
    db.add(new_item)
    plan.total_budget += item_data.amount
    await db.commit()
    await db.refresh(new_item)
    
    return BudgetItemResponse.model_validate(new_item)


@router.delete("/budget-items/{item_id}")
async def delete_budget_item(
    item_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    item_result = await db.execute(
        select(BudgetItem).where(BudgetItem.id == item_id)
    )
    item = item_result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="预算项不存在"
        )
    
    plan_result = await db.execute(
        select(TravelPlan).where(TravelPlan.id == item.travel_plan_id)
    )
    plan = plan_result.scalar_one_or_none()
    
    if plan and plan.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限删除此预算项"
        )
    
    if plan:
        plan.total_budget -= item.amount
    
    await db.delete(item)
    await db.commit()
    
    return {"message": "删除成功"}


@router.get("/plans/{plan_id}/budget-items")
async def get_plan_budget_items(
    plan_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    plan_result = await db.execute(
        select(TravelPlan).where(TravelPlan.id == plan_id)
    )
    plan = plan_result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程计划不存在"
        )
    
    if plan.user_id != current_user.id and not plan.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限查看此行程计划"
        )
    
    result = await db.execute(
        select(BudgetItem).where(BudgetItem.travel_plan_id == plan_id).order_by(BudgetItem.date.asc())
    )
    items = result.scalars().all()
    
    return {
        "items": [BudgetItemResponse.model_validate(i) for i in items],
        "total_budget": plan.total_budget
    }
