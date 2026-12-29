from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# ---------- Users ----------
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=64)


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Categories ----------
class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


# ---------- Products ----------
class ProductCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    artist_or_brand: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    stock: int = Field(default=0, ge=0, le=1_000_000)
    category_id: int
    release_year: int | None = Field(default=None, ge=1000, le=2100)


class ProductUpdate(BaseModel):
  price: Decimal | None = None
  stock: int | None = None


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    artist_or_brand: str
    price: Decimal
    stock: int
    release_year: int | None
    category: CategoryOut