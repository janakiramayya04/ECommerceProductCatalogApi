from pydantic import BaseModel, Field
from typing import Optional, List

# Category Schemas
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)

class CategoryCreate(CategoryBase):
    pass

class CategoryResponse(CategoryBase):
    id: int

    class Config:
        from_attributes = True

# Product Schemas
class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    price: float = Field(..., ge=0.0)
    stock: int = Field(0, ge=0)

class ProductCreate(ProductBase):
    category_id: int

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    price: Optional[float] = Field(None, ge=0.0)
    stock: Optional[int] = Field(None, ge=0)
    category_id: Optional[int] = None

class ProductResponse(ProductBase):
    id: int
    category_id: int

    class Config:
        from_attributes = True

class ProductDetailResponse(ProductResponse):
    category: CategoryResponse

    class Config:
        from_attributes = True

# Pagination Wrap
class PaginatedProductsResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: List[ProductDetailResponse]
