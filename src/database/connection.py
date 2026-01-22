from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
import os
from dotenv import load_dotenv
from contextlib import contextmanager
from .models import Base  # We will create this next

load_dotenv()

# Prioritize .env DATABASE_URL, fallback to local SQLite
DB_URL = os.getenv("DATABASE_URL", "sqlite:///data/university.db")

def get_engine():
    if DB_URL.startswith("sqlite"):
        engine = create_engine(DB_URL, connect_args={'check_same_thread': False})
    else:
        engine = create_engine(DB_URL, pool_recycle=3600)
    return engine

engine = get_engine()
SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))

def init_db():
    os.makedirs('data', exist_ok=True)
    Base.metadata.create_all(bind=engine)

@contextmanager
def get_db():
    """Provide a transactional scope around a series of operations."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
