from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from app.core.database import get_db
from app.core.security import get_current_admin
from app.models.user import User
from app.models.strategy import Strategy
from app.models.destination import Destination
from app.models.comment import Comment
from app.schemas.user import UserResponse
from app.schemas.strategy import StrategyResponse
from app.schemas.destination import DestinationResponse
from app.schemas.comment import CommentResponse

router = APIRouter(prefix="/admin", tags=["后台管理"])


@router.get("/dashboard/stats")
async def get_dashboard_stats(
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    user_count_result = await db.execute(select(func.count()).select_from(User))
    user_count = user_count_result.scalar()
    
    strategy_count_result = await db.execute(select(func.count()).select_from(Strategy))
    strategy_count = strategy_count_result.scalar()
    
    approved_strategy_result = await db.execute(
        select(func.count()).select_from(Strategy).where(Strategy.is_approved == True)
    )
    approved_strategy_count = approved_strategy_result.scalar()
    
    destination_count_result = await db.execute(select(func.count()).select_from(Destination))
    destination_count = destination_count_result.scalar()
    
    comment_count_result = await db.execute(select(func.count()).select_from(Comment))
    comment_count = comment_count_result.scalar()
    
    pending_strategies_result = await db.execute(
        select(func.count()).select_from(Strategy).where(Strategy.is_approved == False)
    )
    pending_strategies = pending_strategies_result.scalar()
    
    return {
        "user_count": user_count,
        "strategy_count": strategy_count,
        "approved_strategy_count": approved_strategy_count,
        "destination_count": destination_count,
        "comment_count": comment_count,
        "pending_strategies": pending_strategies
    }


@router.get("/users")
async def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: str = Query(None),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(User)
    
    if keyword:
        query = query.where(
            or_(
                User.username.contains(keyword),
                User.email.contains(keyword),
                User.nickname.contains(keyword)
            )
        )
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(User.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    users = result.scalars().all()
    
    return {
        "items": [UserResponse.model_validate(u) for u in users],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.put("/users/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能修改自己的状态"
        )
    
    user.is_active = not user.is_active
    await db.commit()
    
    return {"message": "状态更新成功", "is_active": user.is_active}


@router.get("/strategies/pending")
async def get_pending_strategies(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Strategy).where(Strategy.is_approved == False)
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(Strategy.created_at.asc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    strategies = result.scalars().all()
    
    return {
        "items": [StrategyResponse.model_validate(s) for s in strategies],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("/strategies/{strategy_id}/approve")
async def approve_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Strategy).where(Strategy.id == strategy_id))
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="攻略不存在"
        )
    
    if strategy.is_approved:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该攻略已经审核通过"
        )
    
    strategy.is_approved = True
    strategy.status = "published"
    await db.commit()
    
    return {"message": "审核通过"}


@router.post("/strategies/{strategy_id}/reject")
async def reject_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Strategy).where(Strategy.id == strategy_id))
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="攻略不存在"
        )
    
    strategy.is_approved = False
    strategy.status = "rejected"
    await db.commit()
    
    return {"message": "审核拒绝"}


@router.get("/comments/unapproved")
async def get_unapproved_comments(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Comment).where(Comment.is_approved == False)
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(Comment.created_at.asc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    comments = result.scalars().all()
    
    return {
        "items": [CommentResponse.model_validate(c) for c in comments],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("/comments/{comment_id}/approve")
async def approve_comment(
    comment_id: int,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在"
        )
    
    comment.is_approved = True
    await db.commit()
    
    return {"message": "审核通过"}


@router.delete("/comments/{comment_id}")
async def delete_comment_admin(
    comment_id: int,
    current_user: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在"
        )
    
    strategy_id = comment.strategy_id
    await db.delete(comment)
    
    strategy_result = await db.execute(
        select(Strategy).where(Strategy.id == strategy_id)
    )
    strategy = strategy_result.scalar_one_or_none()
    if strategy and strategy.comment_count > 0:
        strategy.comment_count -= 1
    
    await db.commit()
    
    return {"message": "删除成功"}
