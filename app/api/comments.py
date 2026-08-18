from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import Comment, Task, User
from app.schemas.comment import CommentCreate, CommentRead


router = APIRouter(prefix='/tasks/{task_id}/comments', tags=['Comments'])


CurrentUser = Annotated[User, Depends(get_current_user)]
Database = Annotated[Session, Depends(get_db)]


@router.post('/', response_model=CommentRead, status_code=status.HTTP_201_CREATED)
def create_comment(task_id: int, comment_data: CommentCreate, current_user: CurrentUser, db: Database) -> Comment:
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Task not found')

    comment = Comment(text=comment_data.text, author_id=current_user.id, task_id=task_id)

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment


@router.get('/', response_model=list[CommentRead])
def get_comments(task_id: int, current_user: CurrentUser, db: Database) -> list[Comment]:
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Task not found')

    comments = db.scalars(select(Comment).where(Comment.task_id == task_id).order_by(Comment.created_at)).all()

    return list(comments)


@router.delete('/{comment_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(task_id: int, comment_id: int, current_user: CurrentUser, db: Database) -> None:
    comment = db.scalar(select(Comment).where(Comment.id == comment_id, Comment.task_id == task_id))

    if comment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Comment not found')

    if comment.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Only the comment author can delete the comment')

    db.delete(comment)
    db.commit()
