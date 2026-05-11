from pydantic import BaseModel, EmailStr
from typing import Optional

# --- User Schemas ---
class UserBase(BaseModel):
  userld: int
  role: str

class UserCreate(UserBase):
  password: str

class UserResponse(UserBase):
  class Config:
    from_attributes = True

# --- Book Schemas ---
class BookBase(BaseModel):
  title: str
  author: str
  price: float
  stock: int
  desciption: str
  puplisher: str
  category: str

class BookCreate(BookBase):
  pass

class BookResponse(BookBase):
  bookid: int

  class Config:
    from_attributes = True

# --- Cart Schemas ---
class CartBase(BaseModel):
  totalPrice: float

class CartResponse(CartBase):
  cartid: int

  class Config:
    from_attributes = True

# --- Order Schemas ---
class OrderBase(BaseModel):
  status: str
  totalAmount: float

class OrderResponse(OrderBase):
  orderId: int

  class Config:
    from_attributes = True

# --- PromoCode Schemas ---
class PromoCodeSchema(BaseModel):
  code: str
  discount: float

  class Config:
    from_attributes = True

# --- Payment Schemas ---
class PaymentSchema(BaseModel):
  paymentid: int
  method: str
  status: str

  class Config:
    from_attributes = True

# --- Request Schemas (Used in Endpoints) ---
class LoginRequest(BaseModel):
  email: EmailStr
  password: str

class CartItemRequest(BaseModel):
  book_id: int
  quantity: int
  promo_code: Optional[str] = None

class OrderRequest(BaseModel):
  cart_id: int
  promo_code: Optional[str] = None
  payment_method: str