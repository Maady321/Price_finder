from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api import deps
from app.db.models.product import Product as ProductModel
from app.db.models.user import User
from app.schemas.product import Product, ProductCreate, ProductUpdate
from app.services.scraper.engine import scraper_engine

router = APIRouter()

@router.get("/", response_model=List[Product])
def read_products(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    q: str = Query(None),
    category: str = Query(None),
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    """
    Retrieve products with search and category filters.
    """
    from app.services.product_service import ProductService
    products = ProductService.get_products(db, q=q, category=category, owner_id=current_user.id)
    return products[skip : skip + limit]

@router.post("/", response_model=Product)
async def create_product(
    *,
    db: Session = Depends(deps.get_db),
    product_in: ProductCreate,
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    """
    Create new product and trigger initial scrape.
    """
    product = db.query(ProductModel).filter(ProductModel.url == str(product_in.url)).first()
    if product:
        return product # Return existing instead of error for better UX
    
    # Detect selectors based on domain
    from app.services.scraper.selectors import SelectorRegistry
    selectors = SelectorRegistry.get_selectors(str(product_in.url))
    
    scrape_result = await scraper_engine.scrape_product(str(product_in.url), selectors)
    
    if not scrape_result["success"]:
         raise HTTPException(status_code=400, detail=f"Failed to scrape: {scrape_result.get('error')}")

    product = ProductModel(
        title=scrape_result.get("name") or product_in.title or "New Product",
        url=str(product_in.url),
        current_price=scrape_result.get("price") or 0.0,
        target_price=product_in.target_price,
        currency=scrape_result.get("currency", "INR"),
        image_url=scrape_result.get("image_url"),
        category=scrape_result.get("category") or "General",
        brand=scrape_result.get("brand"),
        owner_id=current_user.id
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router.get("/{id}", response_model=Product)
def read_product(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
) -> Any:
    """
    Get product by ID.
    """
    product = db.query(ProductModel).filter(ProductModel.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.put("/{id}", response_model=Product)
def update_product(
    *,
    db: Session = Depends(deps.get_db),
    id: int,
    product_in: ProductUpdate,
) -> Any:
    """
    Update a product.
    """
    product = db.query(ProductModel).filter(ProductModel.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_in.dict(exclude_unset=True)
    for field in update_data:
        setattr(product, field, update_data[field])
    
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
