"""
backend/database.py
Database connection setup using SQLAlchemy, pointed at MySQL (via XAMPP).
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# XAMPP's default MySQL root user has NO password out of the box.
# If you set a password in XAMPP, put it between the colon and the @ sign,
# e.g. "mysql+pymysql://root:mypassword@localhost/plantvision"
DATABASE_URL = "mysql+pymysql://root:@localhost/plantvision"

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