from datetime import datetime
from pydantic import BaseModel


class LikeResponse(BaseModel):
    id: int
    user_id: int
    strategy_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class FavoriteResponse(BaseModel):
    id: int
    user_id: int
    strategy_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class FollowResponse(BaseModel):
    id: int
    follower_id: int
    following_id: int
    created_at: datetime

    class Config:
        from_attributes = True
