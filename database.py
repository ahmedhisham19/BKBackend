from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import certifi

SQLALCHEMY_DATABASE_URL = "mysql+pymysql://efTXBYqMnZ4fpkB.root:99I99xMwwqOiBULy@gateway01.eu-central-1.prod.aws.tidbcloud.com:4000/test"

engine = create_engine(
  SQLALCHEMY_DATABASE_URL,
  connect_args={
    "ssl": {
      "ca": certifi.where()
    }
  },
  pool_recycle=300,
  pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()



# try:
#   connection = engine.connect()
#   print("✅ Connection Successful! TiDB is linked.")
#   connection.close()
# except Exception as e:
#   print(f"❌ Connection Failed: {e}")







# from sqlalchemy import create_engine
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker

# SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:Ahmed%402004@localhost:3306/bookhaven"

# engine = create_engine(
#   SQLALCHEMY_DATABASE_URL
# )
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base = declarative_base()

# def get_db():
#   db = SessionLocal()
#   try:
#     yield db
#   finally:
#     db.close()