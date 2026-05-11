from sqlalchemy import Column, Integer, Text, String, Float, ForeignKey, Table, DateTime, DECIMAL
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Role(Base):
  __tablename__ = "roles"

  role_id = Column(Integer, primary_key=True, index=True)
  role_name = Column(String(50), nullable=False, unique=True)
  
  users = relationship("User", back_populates="role")

wishlist = Table(
  "wishlist",
  Base.metadata,
  Column("user_id", Integer, ForeignKey("users.user_id", ondelete="CASCADE"), primary_key=True),
  Column("book_id", String(255), ForeignKey("books.book_id", ondelete="CASCADE"), primary_key=True),
)

class User(Base):
  __tablename__ = "users"
  
  user_id = Column(Integer, primary_key=True, autoincrement=True)
  fname = Column(String(50))
  lname = Column(String(50))
  email = Column(String(100), unique=True, index=True)
  password = Column(String(255))
  address = Column(Text)
  role_id = Column(Integer, ForeignKey("roles.role_id"))
  
  role = relationship("Role", back_populates="users")
  cart = relationship("Cart", back_populates="users", uselist=False)
  orders = relationship("Order", back_populates="users")
  wishlist_books = relationship("Book", secondary=wishlist, back_populates="favorited_by")

book_authors = Table(
  "book_authors",
  Base.metadata,
  Column("book_id", String(100), ForeignKey("books.book_id"), primary_key=True),
  Column("author_id", Integer, ForeignKey("authors.author_id"), primary_key=True),
)

class Author(Base):
  __tablename__ = "authors"

  author_id = Column(Integer, primary_key=True, index=True)
  fname = Column(String(150))
  
  books = relationship("Book", secondary=book_authors, back_populates="authors")

book_categories = Table(
  "book_categories",
  Base.metadata,
  Column("book_id", String(100), ForeignKey("books.book_id", ondelete="CASCADE"), primary_key=True),
  Column("category_id", Integer, ForeignKey("categories.category_id", ondelete="CASCADE"), primary_key=True)
)

class BookDetail(Base):
  __tablename__ = "book_details"

  book_id = Column(String(255), ForeignKey("books.book_id", ondelete="CASCADE"), primary_key=True)
  views = Column(Integer, default=0)
  rating = Column(Float, default=0.0)
  book_format = Column(String(50))
  lang = Column(String(75))
  pages = Column(Integer)
  isbn = Column(String(255))

  book = relationship("Book", back_populates="details")
class BookImage(Base):
  __tablename__ = "book_images"

  image_id = Column(Integer, primary_key=True, autoincrement=True)
  book_id = Column(String(100), ForeignKey("books.book_id", ondelete="CASCADE"))  
  image_url = Column(Text)

  book = relationship("Book", back_populates="images")

class Book(Base):
  __tablename__ = "books"
  
  book_id = Column(String(100), primary_key=True, index=True)  
  title = Column(String, index=True)
  price = Column(Float, index=False)
  quantity = Column(Integer, index=False)
  description = Column(String, index=False)
  publisher_id = Column(String, index=False)

  authors = relationship("Author", secondary=book_authors, back_populates="books")
  categories = relationship("Category", secondary=book_categories, back_populates="books")
  images = relationship("BookImage", back_populates="book", cascade="all, delete-orphan")
  details = relationship("BookDetail", back_populates="book", uselist=False)
  favorited_by = relationship("User", secondary=wishlist, back_populates="wishlist_books")

class Order(Base):
  __tablename__ = "orders"

  order_id = Column(Integer, primary_key=True, autoincrement=True)
  user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"))
  order_date = Column(DateTime, default=datetime.utcnow)
  order_status = Column(String(50), default="Pending")
  no_of_items = Column(Integer, nullable=False)
  total_price = Column(DECIMAL(10, 2))

  users = relationship("User", back_populates="orders")
  order_items = relationship("OrderItem", back_populates="orders", cascade="all, delete-orphan")
  payments = relationship("Payment", back_populates="orders", uselist=False)

class OrderItem(Base):
  __tablename__ = "order_items"

  item_id = Column(Integer, primary_key=True, autoincrement=True)
  order_id = Column(Integer, ForeignKey("orders.order_id", ondelete="CASCADE"))
  book_id = Column(String(255), ForeignKey("books.book_id", ondelete="CASCADE"))
  item_quantity = Column(Integer, nullable=False)

  orders = relationship("Order", back_populates="order_items")
  book = relationship("Book") 


class Category(Base):
  __tablename__ = "categories"

  category_id = Column(Integer, primary_key=True, index=True)
  category_name = Column(String(100))

  books = relationship("Book", secondary=book_categories, back_populates="categories")

class Cart(Base):
  __tablename__ = "cart"
  
  cart_id = Column(Integer, primary_key=True, index=True)
  totalPrice = Column(Float, index=False)
  user_id = Column(Integer, ForeignKey("users.user_id"))
  
  users = relationship("User", back_populates="cart")

class PromoCode(Base):
  __tablename__ = "promocodes"
  
  code = Column(String(50), primary_key=True, index=True)
  discount = Column(Float, index=False)

class Payment(Base):
  __tablename__ = "payments"
  
  payment_id = Column(Integer, primary_key=True, index=True)
  method = Column(String, index=False)
  status = Column(String, index=True)
  order_id = Column(Integer, ForeignKey("orders.order_id"))
  
  orders = relationship("Order", back_populates="payments")