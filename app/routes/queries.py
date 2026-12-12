from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, col, select

from app.db import get_session
from app.models import Product, ProductChange

router = APIRouter(prefix="/api/v1", tags=["Queries"])


@router.get("/products", response_model=list[Product])
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    session: Session = Depends(get_session),
):
    statement = select(Product).order_by(Product.product_id)
    return session.exec(statement.offset(skip).limit(limit)).all()


@router.get("/products/{product_id}", response_model=Product)
def get_product(product_id: str, session: Session = Depends(get_session)):
    statement = select(Product).where(Product.product_id == product_id.upper())
    product = session.exec(statement).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/changes", response_model=list[ProductChange])
def list_changes(
    product_id: str | None = None,
    limit: int = Query(100, ge=1, le=500),
    session: Session = Depends(get_session),
):
    statement = select(ProductChange)
    if product_id:
        statement = statement.where(ProductChange.product_id == product_id.upper())
    statement = statement.order_by(col(ProductChange.id).desc())  # newest first
    return session.exec(statement.limit(limit)).all()
