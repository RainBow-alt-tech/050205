from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.social import Like, Favorite, Follow
from app.models.strategy import Strategy
from app.schemas.social import LikeResponse, FavoriteResponse, FollowResponse

router = APIRouter(prefix="/social", tags=["社交互动"])


@router.post("/like/{strategy_id}")
async def toggle_like(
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
    existing_like = like_result.scalar_one_or_none()
    
    if existing_like:
        await db.delete(existing_like)
        if strategy.like_count > 0:
            strategy.like_count -= 1
        await db.commit()
        return {"message": "取消点赞", "liked": False}
    else:
        like = Like(user_id=current_user.id, strategy_id=strategy_id)
        db.add(like)
        strategy.like_count += 1
        await db.commit()
        return {"message": "点赞成功", "liked": True}


@router.post("/favorite/{strategy_id}")
async def toggle_favorite(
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
    existing_favorite = favorite_result.scalar_one_or_none()
    
    if existing_favorite:
        await db.delete(existing_favorite)
        if strategy.favorite_count > 0:
            strategy.favorite_count -= 1
        await db.commit()
        return {"message": "取消收藏", "favorited": False}
    else:
        favorite = Favorite(user_id=current_user.id, strategy_id=strategy_id)
        db.add(favorite)
        strategy.favorite_count += 1
        await db.commit()
        return {"message": "收藏成功", "favorited": True}


@router.post("/follow/{user_id}")
async def toggle_follow(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能关注自己"
        )
    
    target_user_result = await db.execute(
        select(User).where(User.id == user_id)
    )
    target_user = target_user_result.scalar_one_or_none()
    
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    follow_result = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id,
            Follow.following_id == user_id
        )
    )
    existing_follow = follow_result.scalar_one_or_none()
    
    if existing_follow:
        await db.delete(existing_follow)
        await db.commit()
        return {"message": "取消关注", "following": False}
    else:
        follow = Follow(follower_id=current_user.id, following_id=user_id)
        db.add(follow)
        await db.commit()
        return {"message": "关注成功", "following": True}


@router.get("/check-like/{strategy_id}")
async def check_like_status(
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
    is_liked = result.scalar_one_or_none() is not None
    return {"liked": is_liked}


@router.get("/check-favorite/{strategy_id}")
async def check_favorite_status(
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
    is_favorited = result.scalar_one_or_none() is not None
    return {"favorited": is_favorited}


@router.get("/check-follow/{user_id}")
async def check_follow_status(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id,
            Follow.following_id == user_id
        )
    )
    is_following = result.scalar_one_or_none() is not None
    return {"following": is_following}
