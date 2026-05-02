from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.strategy import Strategy
from app.models.social import Follow
from app.schemas.user import UserUpdate, UserResponse

router = APIRouter(prefix="/users", tags=["用户管理"])


@router.get("/profile", response_model=UserResponse)
async def get_user_profile(current_user: User = Depends(get_current_active_user)) -> Any:
    return UserResponse.model_validate(current_user)


@router.put("/profile", response_model=UserResponse)
async def update_user_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    update_dict = update_data.model_dump(exclude_unset=True)
    
    if update_dict:
        await db.execute(
            update(User).where(User.id == current_user.id).values(**update_dict)
        )
        await db.commit()
        await db.refresh(current_user)
    
    return UserResponse.model_validate(current_user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return UserResponse.model_validate(user)


@router.post("/{user_id}/follow")
async def follow_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能关注自己"
        )
    
    result = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id,
            Follow.following_id == user_id
        )
    )
    
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已经关注了该用户"
        )
    
    follow = Follow(follower_id=current_user.id, following_id=user_id)
    db.add(follow)
    await db.commit()
    
    return {"message": "关注成功"}


@router.delete("/{user_id}/follow")
async def unfollow_user(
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
    follow = result.scalar_one_or_none()
    
    if not follow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="未关注该用户"
        )
    
    await db.delete(follow)
    await db.commit()
    
    return {"message": "取消关注成功"}


@router.get("/{user_id}/strategies")
async def get_user_strategies(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    result = await db.execute(
        select(Strategy).where(
            Strategy.user_id == user_id,
            Strategy.is_public == True
        ).order_by(Strategy.created_at.desc())
    )
    strategies = result.scalars().all()
    
    return {"items": strategies, "total": len(strategies)}


@router.get("/{user_id}/followers")
async def get_user_followers(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    result = await db.execute(
        select(Follow).where(Follow.following_id == user_id)
    )
    followers = result.scalars().all()
    
    user_ids = [f.follower_id for f in followers]
    users = []
    if user_ids:
        user_result = await db.execute(
            select(User).where(User.id.in_(user_ids))
        )
        users = [UserResponse.model_validate(u) for u in user_result.scalars().all()]
    
    return {"items": users, "total": len(users)}


@router.get("/{user_id}/following")
async def get_user_following(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    result = await db.execute(
        select(Follow).where(Follow.follower_id == user_id)
    )
    following = result.scalars().all()
    
    user_ids = [f.following_id for f in following]
    users = []
    if user_ids:
        user_result = await db.execute(
            select(User).where(User.id.in_(user_ids))
        )
        users = [UserResponse.model_validate(u) for u in user_result.scalars().all()]
    
    return {"items": users, "total": len(users)}
