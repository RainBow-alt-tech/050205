from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户名，3-50个字符")
    email: EmailStr = Field(..., description="邮箱地址")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称，最多50个字符")
    avatar: Optional[str] = Field(None, description="头像URL")
    bio: Optional[str] = Field(None, max_length=500, description="个人简介，最多500个字符")
    phone: Optional[str] = Field(None, max_length=20, description="手机号，最多20个字符")

    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not v.replace('_', '').isalnum():
            raise ValueError('用户名只能包含字母、数字和下划线')
        return v


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100, description="密码，6-100个字符")

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError('密码长度不能少于6位')
        if v.isdigit() or v.isalpha():
            raise ValueError('密码需要包含字母和数字')
        return v


class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户名，3-50个字符")
    email: EmailStr = Field(..., description="邮箱地址")
    password: str = Field(..., min_length=6, max_length=100, description="密码，6-100个字符")

    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not v.replace('_', '').isalnum():
            raise ValueError('用户名只能包含字母、数字和下划线')
        return v


class UserLogin(BaseModel):
    username: str = Field(..., min_length=1, description="用户名或邮箱")
    password: str = Field(..., min_length=1, description="密码")


class UserUpdate(BaseModel):
    nickname: Optional[str] = Field(None, max_length=50, description="昵称，最多50个字符")
    avatar: Optional[str] = Field(None, description="头像URL")
    bio: Optional[str] = Field(None, max_length=500, description="个人简介，最多500个字符")
    phone: Optional[str] = Field(None, max_length=20, description="手机号，最多20个字符")
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="用户名，3-50个字符")
    email: Optional[EmailStr] = Field(None, description="邮箱地址")

    @field_validator('username')
    @classmethod
    def validate_username(cls, v: Optional[str]) -> Optional[str]:
        if v and not v.replace('_', '').isalnum():
            raise ValueError('用户名只能包含字母、数字和下划线')
        return v


class UserListResponse(BaseModel):
    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    nickname: Optional[str] = Field(None, description="昵称")
    avatar: Optional[str] = Field(None, description="头像")
    bio: Optional[str] = Field(None, description="个人简介")
    is_active: bool = Field(..., description="是否激活")
    is_following: Optional[bool] = Field(None, description="当前用户是否关注该用户")
    created_at: datetime = Field(..., description="创建时间")

    class Config:
        from_attributes = True


class UserResponse(UserBase):
    id: int = Field(..., description="用户ID")
    is_active: bool = Field(..., description="是否激活")
    is_admin: bool = Field(..., description="是否管理员")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str = Field(..., description="访问令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
    user: UserResponse = Field(..., description="用户信息")


class TokenPayload(BaseModel):
    sub: Optional[int] = Field(None, description="用户ID")
