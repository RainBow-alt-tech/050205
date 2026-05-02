from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, or_, func
from sqlalchemy.sql.expression import and_
from app.core.database import get_db
from app.core.security import get_current_admin, get_current_active_user
from app.models.destination import Destination
from app.schemas.destination import (
    DestinationCreate, DestinationUpdate,
    DestinationResponse, DestinationListResponse
)

router = APIRouter(prefix="/destinations", tags=["目的地指南"])


@router.get("", response_model=DestinationListResponse)
async def get_destinations(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    is_recommended: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Destination).where(Destination.is_active == True)
    
    if keyword:
        query = query.where(
            or_(
                Destination.name.contains(keyword),
                Destination.name_en.contains(keyword),
                Destination.description.contains(keyword)
            )
        )
    
    if category:
        query = query.where(Destination.category == category)
    
    if is_recommended is not None:
        query = query.where(Destination.is_recommended == is_recommended)
    
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.order_by(Destination.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    destinations = result.scalars().all()
    
    return DestinationListResponse(
        items=[DestinationResponse.model_validate(d) for d in destinations],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{destination_id}", response_model=DestinationResponse)
async def get_destination(
    destination_id: int,
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Destination).where(Destination.id == destination_id)
    )
    destination = result.scalar_one_or_none()
    
    if not destination:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="目的地不存在"
        )
    
    destination.view_count += 1
    await db.commit()
    
    return DestinationResponse.model_validate(destination)


@router.post("", response_model=DestinationResponse)
async def create_destination(
    destination_data: DestinationCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_admin)
) -> Any:
    new_destination = Destination(
        **destination_data.model_dump(exclude={"images", "tags"}),
        images=",".join(destination_data.images) if destination_data.images else None,
        tags=",".join(destination_data.tags) if destination_data.tags else None
    )
    
    db.add(new_destination)
    await db.commit()
    await db.refresh(new_destination)
    
    return DestinationResponse.model_validate(new_destination)


@router.put("/{destination_id}", response_model=DestinationResponse)
async def update_destination(
    destination_id: int,
    update_data: DestinationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_admin)
) -> Any:
    result = await db.execute(
        select(Destination).where(Destination.id == destination_id)
    )
    destination = result.scalar_one_or_none()
    
    if not destination:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="目的地不存在"
        )
    
    update_dict = update_data.model_dump(exclude_unset=True)
    
    if "images" in update_dict and update_dict["images"]:
        update_dict["images"] = ",".join(update_dict["images"])
    if "tags" in update_dict and update_dict["tags"]:
        update_dict["tags"] = ",".join(update_dict["tags"])
    
    for key, value in update_dict.items():
        setattr(destination, key, value)
    
    await db.commit()
    await db.refresh(destination)
    
    return DestinationResponse.model_validate(destination)


@router.delete("/{destination_id}")
async def delete_destination(
    destination_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_admin)
) -> Any:
    result = await db.execute(
        select(Destination).where(Destination.id == destination_id)
    )
    destination = result.scalar_one_or_none()
    
    if not destination:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="目的地不存在"
        )
    
    destination.is_active = False
    await db.commit()
    
    return {"message": "删除成功"}


@router.get("/search")
async def search_destinations(
    keyword: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Destination).where(
            and_(
                Destination.is_active == True,
                or_(
                    Destination.name.contains(keyword),
                    Destination.name_en.contains(keyword),
                    Destination.city.contains(keyword),
                    Destination.province.contains(keyword)
                )
            )
        ).limit(20)
    )
    destinations = result.scalars().all()
    
    return {"items": [DestinationResponse.model_validate(d) for d in destinations]}
