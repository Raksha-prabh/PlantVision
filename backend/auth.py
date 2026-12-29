"""
backend/auth.py
Registration + login for PlantVision, using bcrypt password hashing
and JWT tokens for session handling.
"""

import os
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
import bcrypt
from jose import jwt, JWTError

from backend.database import get_db
from backend.models_db import User

router = APIRouter()

# In a real deployment this secret must come from an environment variable,
# never hard-coded. For this academic project it is fine as a constant,
# but this is worth mentioning as a "future hardening" note in your report.
SECRET_KEY = "plantvision-dev-secret-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 1 day

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)

BCRYPT_MAX_BYTES = 72


class RegisterInput(BaseModel):
    full_name: str = Field(..., min_length=2)
    phone_or_email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)
    preferred_language: str = "en"
    state: Optional[str] = None
    district: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def name_has_no_digits(cls, value: str) -> str:
        if any(character.isdigit() for character in value):
            raise ValueError("Full name must not contain numbers.")
        return value


class LoginInput(BaseModel):
    phone_or_email: str
    password: str
    full_name: Optional[str] = None
    preferred_language: str = "en"
    state: Optional[str] = None
    district: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def name_has_no_digits(cls, value: Optional[str]) -> Optional[str]:
        if value and any(character.isdigit() for character in value):
            raise ValueError("Full name must not contain numbers.")
        return value


def _password_bytes(password: str) -> bytes:
    return password.encode("utf-8")[:BCRYPT_MAX_BYTES]


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_password_bytes(password), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(_password_bytes(plain), hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    if token is None:
        raise credentials_exception
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except (JWTError, ValueError, TypeError):
        raise credentials_exception

    try:
        user = db.query(User).filter(User.id == int(user_id)).first()
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable. Check the backend database configuration.",
        )
    if user is None:
        raise credentials_exception
    return user


def get_optional_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Optional[User]:
    """
    Same as get_current_user but returns None instead of 401 when no valid token
    is supplied. Used by the disease/yield endpoints so anonymous visitors can
    still get a prediction, while logged-in farmers additionally get their
    result stored as personal history for the Farmer Assistant.
    """
    if token is None:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            return None
        return db.query(User).filter(User.id == int(user_id)).first()
    except (JWTError, ValueError, TypeError, SQLAlchemyError):
        return None


def _auth_response(user: User, created: bool = False) -> dict:
    token = create_access_token({"sub": str(user.id)})
    return {
        "access_token": token,
        "token_type": "bearer",
        "created": created,
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "phone_or_email": user.phone_or_email,
            "preferred_language": user.preferred_language,
        },
    }


def _create_user(db: Session, full_name: str, phone_or_email: str, password: str,
                 preferred_language: str = "en", state=None, district=None) -> User:
    user = User(
        full_name=full_name,
        phone_or_email=phone_or_email,
        password_hash=hash_password(password),
        preferred_language=preferred_language or "en",
        state=state,
        district=district,
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database unavailable. Check the backend database configuration.",
        )
    return user


@router.post("/api/auth/register", status_code=201)
def register(payload: RegisterInput, db: Session = Depends(get_db)):
    try:
        phone_or_email = payload.phone_or_email.strip()
        existing = db.query(User).filter(User.phone_or_email == phone_or_email).first()
        if existing:
            raise HTTPException(status_code=400, detail="This phone number/email is already registered.")

        user = _create_user(
            db,
            full_name=payload.full_name.strip(),
            phone_or_email=phone_or_email,
            password=payload.password,
            preferred_language=payload.preferred_language,
            state=payload.state,
            district=payload.district,
        )
        return _auth_response(user)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database unavailable. Check the backend database configuration.",
        )


@router.post("/api/auth/login")
def login(payload: LoginInput, db: Session = Depends(get_db)):
    try:
        phone_or_email = payload.phone_or_email.strip()
        user = db.query(User).filter(User.phone_or_email == phone_or_email).first()

        if user:
            if not verify_password(payload.password, user.password_hash):
                raise HTTPException(status_code=401, detail="Invalid phone/email or password.")
            return _auth_response(user)

        if len(payload.password) < 6:
            raise HTTPException(status_code=400, detail="New farmers need a password of at least 6 characters.")

        full_name = (payload.full_name or "").strip() or phone_or_email.split("@")[0] or "Farmer"
        user = _create_user(
            db,
            full_name=full_name,
            phone_or_email=phone_or_email,
            password=payload.password,
            preferred_language=payload.preferred_language,
            state=payload.state,
            district=payload.district,
        )
        return _auth_response(user, created=True)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database unavailable. Check the backend database configuration.",
        )


@router.get("/api/auth/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "phone_or_email": current_user.phone_or_email,
        "preferred_language": current_user.preferred_language,
        "state": current_user.state,
        "district": current_user.district,
    }
