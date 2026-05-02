from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.comment import Comment
from app.models.strategy import Strategy
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse

router = APIRouter(prefix="/comments", tags=["评论管理"])


@router.get("")
async def get_comments(
    strategy_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Comment).where(
        Comment.strategy_id == strategy_id,
        Comment.parent_id == None
    )
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(Comment.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    comments = result.scalars().all()
    
    return {
        "items": [CommentResponse.model_validate(c) for c in comments],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("", response_model=CommentResponse)
async def create_comment(
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    strategy_result = await db.execute(
        select(Strategy).where(Strategy.id == comment_data.strategy_id)
    )
    strategy = strategy_result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="攻略不存在"
        )
    
    new_comment = Comment(
        **comment_data.model_dump(),
        user_id=current_user.id
    )
    
    db.add(new_comment)
    strategy.comment_count += 1
    await db.commit()
    await db.refresh(new_comment)
    
    return CommentResponse.model_validate(new_comment)


@router.put("/{comment_id}", response_model=CommentResponse)
async def update_comment(
    comment_id: int,
    update_data: CommentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Comment).where(Comment.id == comment_id)
    )
    comment = result.scalar_one_or_none()
    
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在"
        )
    
    if comment.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限修改此评论"
        )
    
    comment.content = update_data.content
    await db.commit()
    await db.refresh(comment)
    
    return CommentResponse.model_validate(comment)


@router.delete("/{comment_id}")
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Comment).where(Comment.id == comment_id)
    )
    comment = result.scalar_one_or_none()
    
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在"
        )
    
    if comment.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限删除此评论"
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


@router.get("/replies/{comment_id}")
async def get_comment_replies(
    comment_id: int,
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Comment).where(Comment.parent_id == comment_id).order_by(Comment.created_at.asc())
    )
    replies = result.scalars().all()
    
    return {"items": [CommentResponse.model_validate(r) for r in replies]}
