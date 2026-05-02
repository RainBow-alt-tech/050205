from typing import Optional
from pydantic import BaseModel, Field, field_validator


class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1, description="页码，从1开始")
    page_size: int = Field(default=10, ge=1, le=100, description="每页数量，最大100")
    keyword: Optional[str] = Field(default=None, max_length=100, description="搜索关键词")
    sort_by: Optional[str] = Field(default=None, description="排序字段")
    sort_order: Optional[str] = Field(default="desc", description="排序方式：asc 或 desc")

    @field_validator('sort_order')
    @classmethod
    def validate_sort_order(cls, v):
        if v and v.lower() not in ['asc', 'desc']:
            return 'desc'
        return v.lower() if v else 'desc'

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size

    def get_order_by(self, valid_fields: dict, default_field: str) -> tuple:
        field = self.sort_by if self.sort_by in valid_fields else default_field
        order = valid_fields.get(field, {}).get(self.sort_order, valid_fields.get(field, {}).get('desc'))
        return order
