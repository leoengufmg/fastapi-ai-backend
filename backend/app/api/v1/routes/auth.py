from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    verify_password,
)
from app.db.session import get_db
from app.schemas.token import Token, TokenRefresh
from app.schemas.user import UserCreate, UserLogin, UserOut
from app.services.user_service import create_user, get_user_by_email

router = APIRouter()


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> UserOut:
    existing = get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = create_user(db, payload)
    return user


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)) -> Token:
    user = get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access = create_access_token(subject=str(user.id))
    refresh = create_refresh_token(subject=str(user.id))
    return Token(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=Token)
def refresh(payload: TokenRefresh) -> Token:
    sub = decode_token(payload.refresh_token)
    if not sub:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    access = create_access_token(subject=sub)
    refresh = create_refresh_token(subject=sub)
    return Token(access_token=access, refresh_token=refresh)


@router.get("/me", response_model=UserOut)
def me(user = Depends(get_current_user)) -> UserOut:
    return user