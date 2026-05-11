from fastapi import FastAPI, Depends, HTTPException, status, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from typing import Optional, List
import models
from database import engine, get_db
import schemas
from recommender import get_smart_recommendations_isbn_only
from sqlalchemy import insert, delete
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", truncate_error=True)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bookhaven API", version="1.0.0")

app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

class CartItem(BaseModel):
  book_id: str
  item_quantity: int
  price: float

class UserRegister(BaseModel):
  first_name: str
  last_name: str
  email: EmailStr
  password: str
  address: str


# --- APIs ---

@app.post("/api/register")
def register_user(user_data: UserRegister, db: Session = Depends(get_db)):
  user_exists = db.query(models.User).filter(models.User.email == user_data.email).first()
  if user_exists:
    raise HTTPException(status_code=400, detail="Email already registered")

  new_user = models.User(
    fname=user_data.first_name,
    lname=user_data.last_name,
    email=user_data.email,
    password=user_data.password,
    address=user_data.address
  )
  
  db.add(new_user)
  db.commit()
  db.refresh(new_user)
  
  return {"message": "User created successfully", "user_id": new_user.user_id}


@app.post("/api/login", response_model=dict)
def login(request: schemas.LoginRequest, db: Session = Depends(get_db)):
  user = db.query(models.User).filter(models.User.email == request.email).first()
  
  if not user or user.password != request.password:
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail="Incorrect email or password"
    )
      
  return {
    "message": "Login successful",
    "user_id": user.user_id,
    "email": user.email,
    "role": user.role.role_name if user.role else "No role assigned"
  }

@app.get("/api/books/search")
def search_and_recommend(query: Optional[str] = None, db: Session = Depends(get_db)):
  books = []
  recommendations = []

  if query:
    books = db.query(models.Book).options(joinedload(models.Book.images)).outerjoin(models.Book.authors).filter(
      models.Book.title.ilike(f"%{query}%") | 
      models.Author.fname.ilike(f"%{query}%") 
    ).distinct().all()

    search_result_ids = [book.book_id for book in books]

    try:
      ai_rec_ids = get_smart_recommendations_isbn_only(query, num=10)
      if ai_rec_ids:
        recommendations = db.query(models.Book).options(joinedload(models.Book.images)).filter(
          models.Book.book_id.in_(ai_rec_ids),
          models.Book.book_id.not_in(search_result_ids)
        ).limit(10).all()
    except Exception as e:
      print(f"AI Error: {e}")
      recommendations = db.query(models.Book).options(joinedload(models.Book.images)).filter(
        models.Book.book_id.not_in(search_result_ids)
      ).limit(3).all()
  else:
    books = db.query(models.Book).options(joinedload(models.Book.images)).limit(10).all()
    search_result_ids = [book.book_id for book in books]
    recommendations = db.query(models.Book).options(joinedload(models.Book.images)).filter(
      models.Book.book_id.not_in(search_result_ids)
    ).limit(5).all()

  return {
    "search_results": [
      {
        "book_id": b.book_id,
        "title": b.title,
        "price": b.price,
        "description": b.description,
        "image_url": b.images[0].image_url if b.images else None
      } for b in books
    ],
    "recommendations": [
      {
        "book_id": r.book_id,
        "title": r.title,
        "price": r.price,
        "description": r.description,
        "image_url": r.images[0].image_url if r.images else None
      } for r in recommendations
    ]
  }

@app.get("/api/books/{book_id}")
def get_book_details(book_id: str, db: Session = Depends(get_db)):
  book = db.query(models.Book).options(
    joinedload(models.Book.details), 
    joinedload(models.Book.images),      
    joinedload(models.Book.authors),    
    joinedload(models.Book.categories)   
  ).filter(models.Book.book_id == book_id).first()

  if not book:
    raise HTTPException(status_code=404, detail="Book not found")

  return {
    "book_id": book.book_id,
    "title": book.title,
    "price": book.price,
    "description": book.description,
    "image_url": book.images[0].image_url if book.images else None,
    "pages": book.details.pages if book.details else None,
    "isbn": book.details.isbn if book.details else None,
    "book_format": book.details.book_format if book.details else None,
    "language": book.details.lang if book.details else None,
    "rating": book.details.rating if book.details else 0,
    "views": book.details.views if book.details else 0,
    "authors": [author.fname for author in book.authors],
    "categories": [cat.category_name for cat in book.categories]
  }

@app.post("/api/cart/add", response_model=dict)
def add_to_cart(item_req: schemas.CartItemRequest, db: Session = Depends(get_db)):
  book = db.query(models.Book).filter(models.Book.book_id == item_req.book_id).first()
  
  if not book:
    raise HTTPException(status_code=404, detail="Book not found")
    
  # Check stock quantity
  if book.quantity< item_req.quantity:
    raise HTTPException(status_code=400, detail="Requested quantity not available in stock")
    
  total_item_price = book.price * item_req.quantity
  
  return {
    "status": "success",
    "item_added": {
      "book_id": book.book_id,
      "title": book.title,
      "quantity": item_req.quantity,
      "unit_price": book.price,
      "total_price": total_item_price
    },
    "message": "Book added to cart successfully"
  }

@app.post("/api/wishlist/add")
def add_to_wishlist(book_id: str, user_id: int, db: Session = Depends(get_db)):
  book = db.query(models.Book).filter(models.Book.book_id == book_id).first()
  if not book:
    raise HTTPException(status_code=404, detail="Book not found")

  try:
    stmt = insert(models.wishlist).values(user_id=user_id, book_id=book_id)
    db.execute(stmt)
    db.commit()
    return {"message": "Book added to wishlist successfully"}
  except Exception as e:
    db.rollback()
    raise HTTPException(status_code=400, detail="Book already in wishlist or error occurred")

@app.delete("/api/wishlist/remove")
def remove_from_wishlist(book_id: str, user_id: int, db: Session = Depends(get_db)):
  stmt = delete(models.wishlist).where(
    models.wishlist.c.user_id == user_id,
    models.wishlist.c.book_id == book_id
  )
  result = db.execute(stmt)
  db.commit()
  
  if result.rowcount == 0:
    raise HTTPException(status_code=404, detail="Item not found in wishlist")
      
  return {"message": "Book removed from wishlist"}

@app.get("/api/wishlist/{user_id}")
def get_user_wishlist(user_id: int, db: Session = Depends(get_db)):
  user = db.query(models.User).filter(models.User.user_id == user_id).first()
  if not user:
    raise HTTPException(status_code=404, detail="User not found")
  
  return {
    "wishlist": [
      {
        "book_id": b.book_id,
        "title": b.title,
        "price": b.price,
        "image_url": b.images[0].image_url if b.images else None
      } for b in user.wishlist_books
    ]
  }


@app.post("/api/orders/place")
def place_order(user_id: int, cart_items: List[CartItem], db: Session = Depends(get_db)):
  try:
    total_price = sum(item.price * item.item_quantity for item in cart_items)
    number_of_items = sum(item.item_quantity for item in cart_items)

    new_order = models.Order(
      user_id=user_id,
      total_price=total_price,
      no_of_items=number_of_items,
      order_status="Pending"
    )
    db.add(new_order)
    db.flush() 

    for item in cart_items:
      book = db.query(models.Book).filter(models.Book.book_id == item.book_id).with_for_update().first()
      
      if not book:
        raise HTTPException(status_code=404, detail=f"Book {item.book_id} not found")
      
      if book.quantity < item.item_quantity:
        raise HTTPException(status_code=400, detail=f"Stock issue for: {book.title}")

      book.quantity -= item.item_quantity

      order_item = models.OrderItem(
        order_id=new_order.order_id,
        book_id=item.book_id,
        item_quantity=item.item_quantity
      )
      db.add(order_item)

    db.commit()
    return {"message": "Success", "order_id": new_order.order_id}

  except Exception as e:
    db.rollback()
    raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
def read_root():
  return {"message": "Welcome to Bookhaven Bookstore"}