from typing import Generic, TypeVar, Optional, List
from pydantic import BaseModel, Field
from datetime import datetime

T = TypeVar('T')


class ApiResponse(BaseModel, Generic[T]):
    code: int = Field(default=200, description="响应状态码")
    message: str = Field(default="success", description="响应消息")
    data: Optional[T] = Field(default=None, description="响应数据")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PaginatedData(BaseModel, Generic[T]):
    items: List[T] = Field(default_factory=list, description="数据列表")
    total: int = Field(default=0, description="总数")
    page: int = Field(default=1, description="当前页码")
    page_size: int = Field(default=10, description="每页数量")
    total_pages: int = Field(default=0, description="总页数")
    has_next: bool = Field(default=False, description="是否有下一页")
    has_prev: bool = Field(default=False, description="是否有上一页")


class PaginatedResponse(ApiResponse[PaginatedData[T]], Generic[T]):
    pass


def success_response(data: T = None, message: str = "success", code: int = 200) -> ApiResponse[T]:
    return ApiResponse(code=code, message=message, data=data)


def paginated_response(
    items: List[T],
    total: int,
    page: int,
    page_size: int,
    message: str = "success"
) -> PaginatedResponse[T]:
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    paginated_data = PaginatedData(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1
    )
    return PaginatedResponse(code=200, message=message, data=paginated_data)


def error_response(message: str = "error", code: int = 400, data: T = None) -> ApiResponse[T]:
    return ApiResponse(code=code, message=message, data=data)
