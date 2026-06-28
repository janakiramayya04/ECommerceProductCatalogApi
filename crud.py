from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, desc, asc, func
from sqlalchemy.orm import joinedload
import models
import schemas

# Category CRUD
async def get_category(db: AsyncSession, category_id: int):
    result = await db.execute(select(models.Category).filter(models.Category.id == category_id))
    return result.scalars().first()

async def get_category_by_name(db: AsyncSession, name: str):
    result = await db.execute(select(models.Category).filter(models.Category.name == name))
    return result.scalars().first()

async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(select(models.Category).offset(skip).limit(limit))
    return result.scalars().all()

async def create_category(db: AsyncSession, category: schemas.CategoryCreate):
    db_category = models.Category(
        name=category.name,
        description=category.description
    )
    db.add(db_category)
    await db.commit()
    await db.refresh(db_category)
    return db_category

async def delete_category(db: AsyncSession, category_id: int):
    db_category = await get_category(db, category_id)
    if db_category:
        await db.delete(db_category)
        await db.commit()
        return True
    return False

# Product CRUD
async def get_product(db: AsyncSession, product_id: int):
    result = await db.execute(
        select(models.Product)
        .filter(models.Product.id == product_id)
    )
    return result.scalars().first()

async def get_product_detail(db: AsyncSession, product_id: int):
    result = await db.execute(
        select(models.Product)
        .options(joinedload(models.Product.category))
        .filter(models.Product.id == product_id)
    )
    return result.scalars().first()

async def create_product(db: AsyncSession, product: schemas.ProductCreate):
    db_product = models.Product(
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        category_id=product.category_id
    )
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return await get_product_detail(db, db_product.id)

async def update_product(db: AsyncSession, product_id: int, product_update: schemas.ProductUpdate):
    db_product = await get_product(db, product_id)
    if not db_product:
        return None
    
    update_data = product_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)
        
    await db.commit()
    await db.refresh(db_product)
    return await get_product_detail(db, product_id)

async def delete_product(db: AsyncSession, product_id: int):
    db_product = await get_product(db, product_id)
    if db_product:
        await db.delete(db_product)
        await db.commit()
        return True
    return False

async def get_products_advanced(
    db: AsyncSession,
    category_id: int = None,
    search: str = None,
    min_price: float = None,
    max_price: float = None,
    sort_by: str = "id",
    sort_order: str = "asc",
    skip: int = 0,
    limit: int = 10
):
    # Base query for counting (without joinedload to keep it lightweight)
    count_query = select(models.Product)
    
    # Query for items
    items_query = select(models.Product).options(joinedload(models.Product.category))
    
    # Apply filtering to both
    for q in [count_query, items_query]:
        if category_id is not None:
            q = q.filter(models.Product.category_id == category_id)
        if search:
            q = q.filter(
                or_(
                    models.Product.name.icontains(search),
                    models.Product.description.icontains(search)
                )
            )
        if min_price is not None:
            q = q.filter(models.Product.price >= min_price)
        if max_price is not None:
            q = q.filter(models.Product.price <= max_price)
        
        # Save reference back
        if q is count_query:
            count_query = q
        else:
            items_query = q
            
    # Get total count
    total_result = await db.execute(select(func.count()).select_from(count_query.subquery()))
    total = total_result.scalar_one()
    
    # Sorting
    allowed_sort_fields = {"id", "name", "price", "stock"}
    if sort_by not in allowed_sort_fields:
        sort_by = "id"
    sort_attr = getattr(models.Product, sort_by)
    
    if sort_order == "desc":
        items_query = items_query.order_by(desc(sort_attr))
    else:
        items_query = items_query.order_by(asc(sort_attr))
        
    # Pagination
    items_query = items_query.offset(skip).limit(limit)
    
    result = await db.execute(items_query)
    items = result.scalars().all()
    
    return total, items
