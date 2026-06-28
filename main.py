from fastapi import FastAPI, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
import models
import schemas
import crud
from database import engine, get_db, AsyncSessionLocal

app = FastAPI(
    title="E-Commerce Product Catalog API",
    description="A scalable REST API for managing an online storefront product catalog. Features include advanced filtering, sorting, pagination, and full CRUD operations for categories and products.",
    version="1.0.0"
)

# Async Database Initialization and Seeding on startup
@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
    await seed_data()

async def seed_data():
    async with AsyncSessionLocal() as db:
        try:
            from sqlalchemy.future import select
            result = await db.execute(select(models.Category))
            if not result.scalars().first():
                # Create categories
                electronics = models.Category(name="Electronics", description="Gadgets, computers, smartphones, and devices")
                books = models.Category(name="Books", description="Literature, textbooks, sci-fi, and technical guides")
                clothing = models.Category(name="Clothing", description="Apparel, shoes, and accessories")
                
                db.add_all([electronics, books, clothing])
                await db.commit()
                await db.refresh(electronics)
                await db.refresh(books)
                await db.refresh(clothing)
                
                # Create products
                p1 = models.Product(name="Smartphone", description="Premium flagship smartphone with 120Hz OLED screen and 108MP camera.", price=699.99, stock=50, category_id=electronics.id)
                p2 = models.Product(name="Laptop", description="High-performance ultra-thin laptop with 32GB RAM and 1TB SSD.", price=1249.99, stock=25, category_id=electronics.id)
                p3 = models.Product(name="Wireless Headphones", description="Active noise cancelling over-ear headphones with 40-hour battery life.", price=199.99, stock=80, category_id=electronics.id)
                
                p4 = models.Product(name="Clean Code", description="A Handbook of Agile Software Craftsmanship by Robert C. Martin.", price=39.99, stock=100, category_id=books.id)
                p5 = models.Product(name="Design Patterns", description="Elements of Reusable Object-Oriented Software by GoF.", price=49.99, stock=45, category_id=books.id)
                
                p6 = models.Product(name="Running Shoes", description="Breathable and lightweight running sneakers with cushioned soles.", price=89.99, stock=60, category_id=clothing.id)
                p7 = models.Product(name="Winter Jacket", description="Waterproof windbreaker jacket with thermal lining.", price=119.99, stock=35, category_id=clothing.id)
                
                db.add_all([p1, p2, p3, p4, p5, p6, p7])
                await db.commit()
                print("Database successfully seeded with categories and products.")
        except Exception as e:
            print(f"Error seeding database: {e}")

# ROOT
@app.get("/", tags=["General"])
async def read_root():
    return {
        "message": "Welcome to the E-Commerce Product Catalog API (Async Postgres)",
        "docs": "/docs",
        "redoc": "/redoc"
    }

# CATEGORIES ENDPOINTS
@app.post("/categories", response_model=schemas.CategoryResponse, status_code=status.HTTP_201_CREATED, tags=["Categories"])
async def create_category(category: schemas.CategoryCreate, db: AsyncSession = Depends(get_db)):
    db_category = await crud.get_category_by_name(db, name=category.name)
    if db_category:
        raise HTTPException(status_code=400, detail="Category name already exists")
    return await crud.create_category(db=db, category=category)

@app.get("/categories", response_model=List[schemas.CategoryResponse], tags=["Categories"])
async def read_categories(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    return await crud.get_categories(db, skip=skip, limit=limit)

@app.get("/categories/{category_id}", response_model=schemas.CategoryResponse, tags=["Categories"])
async def read_category(category_id: int, db: AsyncSession = Depends(get_db)):
    db_category = await crud.get_category(db, category_id=category_id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")
    return db_category

@app.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Categories"])
async def delete_category(category_id: int, db: AsyncSession = Depends(get_db)):
    success = await crud.delete_category(db, category_id=category_id)
    if not success:
        raise HTTPException(status_code=404, detail="Category not found")
    return None

# PRODUCTS ENDPOINTS
@app.post("/products", response_model=schemas.ProductDetailResponse, status_code=status.HTTP_201_CREATED, tags=["Products"])
async def create_product(product: schemas.ProductCreate, db: AsyncSession = Depends(get_db)):
    db_category = await crud.get_category(db, category_id=product.category_id)
    if not db_category:
        raise HTTPException(status_code=400, detail="Associated category ID does not exist")
    return await crud.create_product(db=db, product=product)

@app.get("/products", response_model=schemas.PaginatedProductsResponse, tags=["Products"])
async def read_products(
    category_id: Optional[int] = Query(None, description="Filter products by Category ID"),
    search: Optional[str] = Query(None, description="Substring search on product name/description"),
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    sort_by: Optional[str] = Query("id", description="Field to sort by (id, name, price, stock)"),
    sort_order: Optional[str] = Query("asc", description="Sort direction (asc, desc)"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    skip = (page - 1) * limit
    total, items = await crud.get_products_advanced(
        db=db,
        category_id=category_id,
        search=search,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        sort_order=sort_order,
        skip=skip,
        limit=limit
    )
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "items": items
    }

@app.get("/products/{product_id}", response_model=schemas.ProductDetailResponse, tags=["Products"])
async def read_product(product_id: int, db: AsyncSession = Depends(get_db)):
    db_product = await crud.get_product_detail(db, product_id=product_id)
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

@app.put("/products/{product_id}", response_model=schemas.ProductDetailResponse, tags=["Products"])
async def update_product(product_id: int, product_update: schemas.ProductUpdate, db: AsyncSession = Depends(get_db)):
    if product_update.category_id is not None:
        db_category = await crud.get_category(db, category_id=product_update.category_id)
        if not db_category:
            raise HTTPException(status_code=400, detail="Associated category ID does not exist")
            
    db_product = await crud.update_product(db=db, product_id=product_id, product_update=product_update)
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Products"])
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    success = await crud.delete_product(db, product_id=product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return None
