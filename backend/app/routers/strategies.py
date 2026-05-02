from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, and_
import json
from app.core.database import get_db
from app.core.security import get_current_active_user, get_current_admin
from app.utils.cloud_storage import get_storage
from app.models.user import User
from app.models.strategy import Strategy, StrategyImage
from app.models.social import Like, Favorite
from app.schemas.strategy import (
    StrategyCreate, StrategyUpdate,
    StrategyResponse, StrategyListResponse
)

router = APIRouter(prefix="/strategies", tags=["攻略发布"])


@router.get("", response_model=StrategyListResponse)
async def get_strategies(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: Optional[str] = None,
    destination_id: Optional[int] = None,
    user_id: Optional[int] = None,
    is_approved: bool = True,
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Strategy).where(Strategy.is_public == True)
    
    if is_approved is not None:
        query = query.where(Strategy.is_approved == is_approved)
    
    if keyword:
        query = query.where(
            or_(
                Strategy.title.contains(keyword),
                Strategy.brief.contains(keyword),
                Strategy.content.contains(keyword)
            )
        )
    
    if destination_id:
        query = query.where(Strategy.destination_id == destination_id)
    
    if user_id:
        query = query.where(Strategy.user_id == user_id)
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(Strategy.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    strategies = result.scalars().all()
    
    return StrategyListResponse(
        items=[StrategyResponse.model_validate(s) for s in strategies],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/my", response_model=StrategyListResponse)
async def get_my_strategies(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Strategy).where(Strategy.user_id == current_user.id)
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(Strategy.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    strategies = result.scalars().all()
    
    return StrategyListResponse(
        items=[StrategyResponse.model_validate(s) for s in strategies],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{strategy_id}", response_model=StrategyResponse)
async def get_strategy(
    strategy_id: int,
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Strategy).where(Strategy.id == strategy_id)
    )
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="攻略不存在"
        )
    
    if not strategy.is_public and not strategy.is_approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="该攻略未公开"
        )
    
    strategy.view_count += 1
    await db.commit()
    
    return StrategyResponse.model_validate(strategy)


@router.post("", response_model=StrategyResponse)
async def create_strategy(
    strategy_data: StrategyCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    new_strategy = Strategy(
        **strategy_data.model_dump(exclude={"tags"}),
        user_id=current_user.id,
        tags=",".join(strategy_data.tags) if strategy_data.tags else None
    )
    
    db.add(new_strategy)
    await db.commit()
    await db.refresh(new_strategy)
    
    return StrategyResponse.model_validate(new_strategy)


@router.put("/{strategy_id}", response_model=StrategyResponse)
async def update_strategy(
    strategy_id: int,
    update_data: StrategyUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Strategy).where(Strategy.id == strategy_id)
    )
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="攻略不存在"
        )
    
    if strategy.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限修改此攻略"
        )
    
    update_dict = update_data.model_dump(exclude_unset=True)
    
    if "tags" in update_dict and update_dict["tags"]:
        update_dict["tags"] = ",".join(update_dict["tags"])
    
    for key, value in update_dict.items():
        setattr(strategy, key, value)
    
    await db.commit()
    await db.refresh(strategy)
    
    return StrategyResponse.model_validate(strategy)


@router.delete("/{strategy_id}")
async def delete_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Strategy).where(Strategy.id == strategy_id)
    )
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="攻略不存在"
        )
    
    if strategy.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限删除此攻略"
        )
    
    await db.delete(strategy)
    await db.commit()
    
    return {"message": "删除成功"}


@router.post("/upload-image")
async def upload_strategy_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只允许上传图片文件"
        )
    
    file_content = await file.read()
    storage = get_storage()
    file_url = await storage.upload_file(file_content, file.filename, "strategies")
    
    return {"url": file_url}


@router.post("/{strategy_id}/like")
async def like_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Strategy).where(Strategy.id == strategy_id)
    )
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="攻略不存在"
        )
    
    like_result = await db.execute(
        select(Like).where(
            Like.user_id == current_user.id,
            Like.strategy_id == strategy_id
        )
    )
    
    if like_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已经点赞了"
        )
    
    like = Like(user_id=current_user.id, strategy_id=strategy_id)
    db.add(like)
    strategy.like_count += 1
    await db.commit()
    
    return {"message": "点赞成功"}


@router.delete("/{strategy_id}/like")
async def unlike_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Like).where(
            Like.user_id == current_user.id,
            Like.strategy_id == strategy_id
        )
    )
    like = result.scalar_one_or_none()
    
    if not like:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="未点赞"
        )
    
    await db.delete(like)
    
    strategy_result = await db.execute(
        select(Strategy).where(Strategy.id == strategy_id)
    )
    strategy = strategy_result.scalar_one_or_none()
    if strategy and strategy.like_count > 0:
        strategy.like_count -= 1
    
    await db.commit()
    
    return {"message": "取消点赞成功"}


@router.post("/{strategy_id}/favorite")
async def favorite_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Strategy).where(Strategy.id == strategy_id)
    )
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="攻略不存在"
        )
    
    favorite_result = await db.execute(
        select(Favorite).where(
            Favorite.user_id == current_user.id,
            Favorite.strategy_id == strategy_id
        )
    )
    
    if favorite_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已经收藏了"
        )
    
    favorite = Favorite(user_id=current_user.id, strategy_id=strategy_id)
    db.add(favorite)
    strategy.favorite_count += 1
    await db.commit()
    
    return {"message": "收藏成功"}


@router.delete("/{strategy_id}/favorite")
async def unfavorite_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Favorite).where(
            Favorite.user_id == current_user.id,
            Favorite.strategy_id == strategy_id
        )
    )
    favorite = result.scalar_one_or_none()
    
    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="未收藏"
        )
    
    await db.delete(favorite)
    
    strategy_result = await db.execute(
        select(Strategy).where(Strategy.id == strategy_id)
    )
    strategy = strategy_result.scalar_one_or_none()
    if strategy and strategy.favorite_count > 0:
        strategy.favorite_count -= 1
    
    await db.commit()
    
    return {"message": "取消收藏成功"}


@router.get("/my/favorites", response_model=StrategyListResponse)
async def get_my_favorites(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Strategy).join(
        Favorite, Favorite.strategy_id == Strategy.id
    ).where(Favorite.user_id == current_user.id)
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(Favorite.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    strategies = result.scalars().all()
    
    return StrategyListResponse(
        items=[StrategyResponse.model_validate(s) for s in strategies],
        total=total,
        page=page,
        page_size=page_size
    )
