from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.auth import require_admin, require_customer
from app.database import get_db
from app.models import Category, Product
from app.schemas import CategoryOut, ProductCreate, ProductOut, ProductUpdate

router = APIRouter(tags=["Products"])


# Small helper: find a product or stop with a 404
def find_product(product_id: int, db: Session) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# Anyone: list categories (used by the dropdowns)
@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).order_by(Category.name).all()


# Anyone: list products, with optional filters
@router.get("/products", response_model=list[ProductOut])
def list_products(
    category_id: int | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Product).options(joinedload(Product.category))

    if category_id is not None:
        query = query.filter(Product.category_id == category_id)

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Product.title.ilike(pattern),
                Product.artist_or_brand.ilike(pattern),
            )
        )

    return query.order_by(Product.id).all()


# Admin: add a product
@router.post(
    "/products",
    response_model=ProductOut,
    status_code=201,
    dependencies=[Depends(require_admin)],
)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    if db.get(Category, data.category_id) is None:
        raise HTTPException(status_code=400, detail="Category does not exist")

    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


# Admin: change price and/or stock
@router.put(
    "/products/{product_id}",
    response_model=ProductOut,
    dependencies=[Depends(require_admin)],
)
def update_product(
    product_id: int, data: ProductUpdate, db: Session = Depends(get_db)
):
    product = find_product(product_id, db)

    # exclude_unset = only the fields that were actually sent
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


# Admin: delete a product
@router.delete(
    "/products/{product_id}",
    status_code=204,
    dependencies=[Depends(require_admin)],
)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = find_product(product_id, db)
    db.delete(product)
    db.commit()


# Customer: buy one item
@router.patch(
    "/products/{product_id}/buy",
    response_model=ProductOut,
    dependencies=[Depends(require_customer)],
)
def buy_product(product_id: int, db: Session = Depends(get_db)):
    # with_for_update locks the row, so two people can't buy the last item
    product = db.get(Product, product_id, with_for_update=True)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock == 0: # type: ignore
        raise HTTPException(status_code=400, detail="Out of stock")

    product.stock -= 1  # type: ignore
    db.commit()
    db.refresh(product)
    return product