from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.rate_limit import limit_auth_requests
from app.core.security import create_access_token
from app.db.session import get_db
from app.schemas.auth import LoginRequest, Token, UserCreate
from app.schemas.user import UserRead
from app.services.auth_service import authenticate_user, create_user, get_user_by_email

router = APIRouter(
    prefix="/auth", tags=["auth"], dependencies=[Depends(limit_auth_requests)]
)


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(data: UserCreate, db: Annotated[Session, Depends(get_db)]) -> UserRead:
    existing_user = get_user_by_email(db, str(data.email))
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )
    return create_user(db, data)


@router.post("/login", response_model=Token)
def login_user(data: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> Token:
    user = authenticate_user(db, str(data.email), data.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    return Token(access_token=create_access_token(subject=user.id))
