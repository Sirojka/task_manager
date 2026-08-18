from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.db.models import Task, TaskStatus, User
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate


router = APIRouter(prefix='/tasks', tags=['Tasks'])


CurrentUser = Annotated[User, Depends(get_current_user)]
Database = Annotated[Session, Depends(get_db)]


@router.post('/', response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(task_data: TaskCreate, current_user: CurrentUser, db: Database) -> Task:
    if task_data.assignee_id is not None:
        assignee = db.get(User, task_data.assignee_id)

        if assignee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Assignee not found')

    task = Task(
        title=task_data.title,
        description=task_data.description,
        due_date=task_data.due_date,
        creator_id=current_user.id,
        assignee_id=task_data.assignee_id,
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@router.get('/', response_model=list[TaskRead])
def get_tasks(current_user: CurrentUser, db: Database) -> list[Task]:
    tasks = db.scalars(select(Task).order_by(Task.created_at.desc())).all()

    return list(tasks)


@router.get('/{task_id}', response_model=TaskRead)
def get_task(task_id: int, current_user: CurrentUser, db: Database) -> Task:
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Task not found')

    return task


@router.patch('/{task_id}', response_model=TaskRead)
def update_task(task_id: int, task_data: TaskUpdate, current_user: CurrentUser, db: Database) -> Task:
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Task not found')

    if task.creator_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Only the task creator can edit the task')

    if task_data.assignee_id is not None:
        assignee = db.get(User, task_data.assignee_id)

        if assignee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Assignee not found')

    update_data = task_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    return task


@router.delete('/{task_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, current_user: CurrentUser, db: Database) -> None:
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Task not found')

    if task.creator_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Only the task creator can delete the task')

    db.delete(task)
    db.commit()


@router.post('/{task_id}/complete', response_model=TaskRead)
def complete_task(task_id: int, current_user: CurrentUser, db: Database) -> Task:
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Task not found')

    if current_user.id not in {task.creator_id, task.assignee_id}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Only the task creator or assignee can complete the task')

    task.status = TaskStatus.COMPLETED

    db.commit()
    db.refresh(task)

    return task
