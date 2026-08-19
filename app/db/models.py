from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class TaskStatus(StrEnum):
    TODO = 'todo'
    IN_PROGRESS = 'in_progress'
    COMPLETED = 'completed'


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    created_tasks: Mapped[list['Task']] = relationship(back_populates='creator', foreign_keys='Task.creator_id')
    assigned_tasks: Mapped[list['Task']] = relationship(back_populates='assignee', foreign_keys='Task.assignee_id')
    comments: Mapped[list['Comment']] = relationship(back_populates='author')


class Task(Base):
    __tablename__ = 'tasks'

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    due_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    creator_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False, index=True)
    assignee_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'), nullable=True, index=True)
    creator: Mapped['User'] = relationship(back_populates='created_tasks', foreign_keys=[creator_id])
    assignee: Mapped['User | None'] = relationship(back_populates='assigned_tasks', foreign_keys=[assignee_id])
    comments: Mapped[list['Comment']] = relationship(back_populates='task',
                                                     cascade='all,delete-orphan',
                                                     lazy='selectin')


class Comment(Base):
    __tablename__ = 'comments'

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    author_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False, index=True)
    task_id: Mapped[int] = mapped_column(ForeignKey('tasks.id'), nullable=False, index=True)
    author: Mapped['User'] = relationship(back_populates='comments')
    task: Mapped['Task'] = relationship(back_populates='comments')
