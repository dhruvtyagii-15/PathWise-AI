import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Resolve project root
_BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_BACKEND_DIR)

load_dotenv(os.path.join(_PROJECT_ROOT, ".env"))

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

# Fallback to SQLite if DATABASE_URL is empty
if not DATABASE_URL:
    _sqlite_path = os.path.join(_PROJECT_ROOT, "routewise.db")
    DATABASE_URL = f"sqlite:///{_sqlite_path}"
    print(f"[database.py] Using SQLite fallback: {_sqlite_path}")
elif DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
