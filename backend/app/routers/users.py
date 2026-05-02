from typing import Any, List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, and_, or_
from sqlalchemy.orm import selectinload, joinedload
from app.core.database import get_db
from app.core.security import get_current_active_user
from app.core.response import success_response, paginated_response, ApiResponse, PaginatedResponse
from app.core.pagination import PaginationParams
from app.core.exceptions import (
    AppError, NotFoundError, ValidationError, 
    ConflictError, AuthorizationError
)
from app.core.rate_limit import follow_limiter
from app.core.logger import log_operation
from app.models.user import User
from app.models.strategy import Strategy
from app.models.social import Follow
from app.schemas.user import UserUpdate, UserResponse, UserListResponse
import logging

router = APIRouter(prefix="/users", tags=["用户管理"])
logger = logging.getLogger(__name__)


@router.get("/profile", response_model=ApiResponse[UserResponse])
async def get_user_profile(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    log_operation(
        logger=logger,
        operation="GET_PROFILE",
        resource_type="USER",
        resource_id=current_user.id,
        user_id=current_user.id,
        success=True
    )
    return success_response(data=UserResponse.model_validate(current_user))


@router.put("/profile", response_model=ApiResponse[UserResponse])
async def update_user_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    update_dict = update_data.model_dump(exclude_unset=True)
    
    if update_dict.get('username') and update_dict['username'] != current_user.username:
        existing = await db.execute(
            select(User).where(
                User.username == update_dict['username'],
                User.id != current_user.id
            )
        )
        if existing.scalar_one_or_none():
            raise ValidationError(message="用户名已存在")
    
    if update_dict.get('email') and update_dict['email'] != current_user.email:
        existing = await db.execute(
            select(User).where(
                User.email == update_dict['email'],
                User.id != current_user.id
            )
        )
        if existing.scalar_one_or_none():
            raise ValidationError(message="邮箱已被使用")
    
    if update_dict:
        await db.execute(
            update(User).where(User.id == current_user.id).values(**update_dict)
        )
        await db.commit()
        await db.refresh(current_user)
    
    log_operation(
        logger=logger,
        operation="UPDATE_PROFILE",
        resource_type="USER",
        resource_id=current_user.id,
        user_id=current_user.id,
        success=True,
        message="Profile updated successfully"
    )
    
    return success_response(data=UserResponse.model_validate(current_user))


@router.get("/search", response_model=PaginatedResponse[UserListResponse])
async def search_users(
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    count_query = select(func.count(User.id))
    query = select(User).options(selectinload(User.followers), selectinload(User.following))
    
    if pagination.keyword:
        keyword = f"%{pagination.keyword}%"
        condition = or_(
            User.username.ilike(keyword),
            User.nickname.ilike(keyword),
            User.email.ilike(keyword)
        )
        count_query = count_query.where(condition)
        query = query.where(condition)
    
    if pagination.sort_by and pagination.sort_by in ['username', 'nickname', 'created_at', 'id']:
        sort_field = getattr(User, pagination.sort_by)
        if pagination.sort_order == 'desc':
            query = query.order_by(sort_field.desc())
        else:
            query = query.order_by(sort_field.asc())
    else:
        query = query.order_by(User.created_at.desc())
    
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.offset(pagination.offset).limit(pagination.limit)
    result = await db.execute(query)
    users = result.scalars().all()
    
    user_responses = []
    for user in users:
        user_data = UserListResponse.model_validate(user)
        is_following = any(f.follower_id == current_user.id for f in user.followers)
        user_data.is_following = is_following
        user_responses.append(user_data)
    
    return paginated_response(
        items=user_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get("/{user_id}", response_model=ApiResponse[UserResponse])
async def get_user_by_id(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    result = await db.execute(
        select(User)
        .options(selectinload(User.followers), selectinload(User.following))
        .where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise NotFoundError(message="用户不存在")
    
    log_operation(
        logger=logger,
        operation="GET_USER",
        resource_type="USER",
        resource_id=user_id,
        user_id=current_user.id,
        success=True
    )
    
    return success_response(data=UserResponse.model_validate(user))


@router.post("/{user_id}/follow", response_model=ApiResponse[dict])
async def follow_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _=Depends(follow_limiter)
) -> Any:
    if user_id == current_user.id:
        raise ValidationError(message="不能关注自己")
    
    target_result = await db.execute(select(User).where(User.id == user_id))
    target_user = target_result.scalar_one_or_none()
    
    if not target_user:
        raise NotFoundError(message="目标用户不存在")
    
    existing_result = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id,
            Follow.following_id == user_id
        )
    )
    
    if existing_result.scalar_one_or_none():
        raise ConflictError(message="已经关注了该用户")
    
    follow = Follow(follower_id=current_user.id, following_id=user_id)
    db.add(follow)
    await db.commit()
    
    log_operation(
        logger=logger,
        operation="FOLLOW_USER",
        resource_type="FOLLOW",
        resource_id=user_id,
        user_id=current_user.id,
        success=True,
        message=f"User {current_user.id} followed user {user_id}"
    )
    
    return success_response(
        data={"message": "关注成功", "is_following": True},
        message="关注成功"
    )


@router.delete("/{user_id}/follow", response_model=ApiResponse[dict])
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
        raise NotFoundError(message="未关注该用户")
    
    await db.delete(follow)
    await db.commit()
    
    log_operation(
        logger=logger,
        operation="UNFOLLOW_USER",
        resource_type="FOLLOW",
        resource_id=user_id,
        user_id=current_user.id,
        success=True,
        message=f"User {current_user.id} unfollowed user {user_id}"
    )
    
    return success_response(
        data={"message": "取消关注成功", "is_following": False},
        message="取消关注成功"
    )


@router.get("/{user_id}/strategies", response_model=PaginatedResponse[dict])
async def get_user_strategies(
    user_id: int,
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    target_result = await db.execute(select(User).where(User.id == user_id))
    if not target_result.scalar_one_or_none():
        raise NotFoundError(message="用户不存在")
    
    can_view_private = user_id == current_user.id or current_user.is_admin
    
    count_query = select(func.count(Strategy.id)).where(Strategy.user_id == user_id)
    query = (
        select(Strategy)
        .options(
            selectinload(Strategy.author),
            selectinload(Strategy.destination),
            selectinload(Strategy.likes),
            selectinload(Strategy.favorites)
        )
        .where(Strategy.user_id == user_id)
    )
    
    if not can_view_private:
        count_query = count_query.where(Strategy.is_public == True)
        query = query.where(Strategy.is_public == True)
    
    if pagination.keyword:
        keyword = f"%{pagination.keyword}%"
        condition = Strategy.title.ilike(keyword)
        count_query = count_query.where(condition)
        query = query.where(condition)
    
    query = query.order_by(Strategy.created_at.desc())
    
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.offset(pagination.offset).limit(pagination.limit)
    result = await db.execute(query)
    strategies = result.scalars().all()
    
    strategy_items = []
    for strategy in strategies:
        is_liked = any(l.user_id == current_user.id for l in strategy.likes)
        is_favorited = any(f.user_id == current_user.id for f in strategy.favorites)
        
        strategy_items.append({
            "id": strategy.id,
            "title": strategy.title,
            "summary": strategy.summary,
            "cover_image": strategy.cover_image,
            "view_count": strategy.view_count,
            "like_count": strategy.like_count,
            "comment_count": strategy.comment_count,
            "is_public": strategy.is_public,
            "status": strategy.status,
            "created_at": strategy.created_at,
            "updated_at": strategy.updated_at,
            "author": {
                "id": strategy.author.id,
                "username": strategy.author.username,
                "nickname": strategy.author.nickname,
                "avatar": strategy.author.avatar
            } if strategy.author else None,
            "destination": {
                "id": strategy.destination.id,
                "name": strategy.destination.name,
                "location": strategy.destination.location
            } if strategy.destination else None,
            "is_liked": is_liked,
            "is_favorited": is_favorited
        })
    
    return paginated_response(
        items=strategy_items,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get("/{user_id}/followers", response_model=PaginatedResponse[UserListResponse])
async def get_user_followers(
    user_id: int,
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    target_result = await db.execute(select(User).where(User.id == user_id))
    if not target_result.scalar_one_or_none():
        raise NotFoundError(message="用户不存在")
    
    count_query = (
        select(func.count(Follow.id))
        .where(Follow.following_id == user_id)
    )
    
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = (
        select(User)
        .join(Follow, Follow.follower_id == User.id)
        .options(selectinload(User.followers))
        .where(Follow.following_id == user_id)
    )
    
    if pagination.keyword:
        keyword = f"%{pagination.keyword}%"
        query = query.where(
            or_(
                User.username.ilike(keyword),
                User.nickname.ilike(keyword)
            )
        )
    
    query = query.order_by(Follow.created_at.desc())
    query = query.offset(pagination.offset).limit(pagination.limit)
    
    result = await db.execute(query)
    users = result.scalars().unique().all()
    
    user_responses = []
    for user in users:
        user_data = UserListResponse.model_validate(user)
        is_following = any(f.follower_id == current_user.id for f in user.followers)
        user_data.is_following = is_following
        user_responses.append(user_data)
    
    return paginated_response(
        items=user_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get("/{user_id}/following", response_model=PaginatedResponse[UserListResponse])
async def get_user_following(
    user_id: int,
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    target_result = await db.execute(select(User).where(User.id == user_id))
    if not target_result.scalar_one_or_none():
        raise NotFoundError(message="用户不存在")
    
    count_query = (
        select(func.count(Follow.id))
        .where(Follow.follower_id == user_id)
    )
    
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = (
        select(User)
        .join(Follow, Follow.following_id == User.id)
        .options(selectinload(User.followers))
        .where(Follow.follower_id == user_id)
    )
    
    if pagination.keyword:
        keyword = f"%{pagination.keyword}%"
        query = query.where(
            or_(
                User.username.ilike(keyword),
                User.nickname.ilike(keyword)
            )
        )
    
    query = query.order_by(Follow.created_at.desc())
    query = query.offset(pagination.offset).limit(pagination.limit)
    
    result = await db.execute(query)
    users = result.scalars().unique().all()
    
    user_responses = []
    for user in users:
        user_data = UserListResponse.model_validate(user)
        is_following = any(f.follower_id == current_user.id for f in user.followers)
        user_data.is_following = is_following
        user_responses.append(user_data)
    
    return paginated_response(
        items=user_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get("/{user_id}/follow-status", response_model=ApiResponse[dict])
async def get_follow_status(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    if user_id == current_user.id:
        return success_response(data={
            "is_following": False,
            "is_followed_by": False,
            "user_id": user_id
        })
    
    target_result = await db.execute(select(User).where(User.id == user_id))
    if not target_result.scalar_one_or_none():
        raise NotFoundError(message="用户不存在")
    
    is_following_result = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id,
            Follow.following_id == user_id
        )
    )
    is_following = is_following_result.scalar_one_or_none() is not None
    
    is_followed_by_result = await db.execute(
        select(Follow).where(
            Follow.follower_id == user_id,
            Follow.following_id == current_user.id
        )
    )
    is_followed_by = is_followed_by_result.scalar_one_or_none() is not None
    
    return success_response(data={
        "is_following": is_following,
        "is_followed_by": is_followed_by,
        "user_id": user_id
    })
