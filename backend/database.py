"""
backend/database.py
Database connection setup for PlantVision.

By default the app uses a local SQLite file so it works immediately without
XAMPP/MySQL. To use MySQL instead, set the PLANTVISION_DATABASE_URL environment
variable, e.g.:

    PLANTVISION_DATABASE_URL=mysql+pymysql://root:@localhost/plantvision
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "plantvision.db")

DEFAULT_DATABASE_URL = f"sqlite:///{DB_PATH}"
DATABASE_URL = os.environ.get("PLANTVISION_DATABASE_URL", DEFAULT_DATABASE_URL)

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency that provides a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
