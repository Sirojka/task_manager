from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.db.database import get_db
from app.db.models import User
from app.schemas.auth import Token
from app.schemas.user import UserCreate, UserRead
from app.api.dependencies import get_current_user


router = APIRouter(prefix='/auth', tags=['Authentication'])


@router.post('/register', response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Annotated[Session, Depends(get_db)]) -> User:
    existing_user = db.scalar(select(User).where((User.username == user_data.username) | (User.email == user_data.email)),)

    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Username or email already exists')

    user = User(username=user_data.username, email=user_data.email, hashed_password=hash_password(user_data.password))

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

@router.post('/login', response_model=Token)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[Session, Depends(get_db)]) -> Token:
    user = db.scalar(select(User).where(User.username == form_data.username))

    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Incorrect username or password',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    access_token = create_access_token(str(user.id))

    return Token(access_token=access_token)

@router.get('/me', response_model=UserRead)
def get_me(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    return current_user
