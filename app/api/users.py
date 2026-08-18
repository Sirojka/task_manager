from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import User
from app.schemas.user import UserRead


router = APIRouter(prefix='/users', tags=['Users'])


@router.get('/', response_model=list[UserRead])
def get_users(current_user: Annotated[User, Depends(get_current_user)],
              db: Annotated[Session, Depends(get_db)]) -> list[User]:
    users = db.scalars(select(User).order_by(User.username)).all()

    return list(users)


@router.get('/{user_id}', response_model=UserRead)
def get_user(user_id: int, current_user: Annotated[User, Depends(get_current_user)],
             db: Annotated[Session, Depends(get_db)]) -> User:
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')

    return user
