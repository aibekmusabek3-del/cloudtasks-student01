from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Task, User
from app.schemas.task import TaskInput


def ensure_task_access(task: Task, user: User) -> None:
    allowed = user.role == "admin" or task.owner_id == user.id
    if not allowed:
        raise HTTPException(403, "Task access forbidden")


def find_task(db: Session, task_id: int, user: User) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(404, "Task not found")
    ensure_task_access(task, user)
    return task


def list_tasks(db: Session, status: str | None, user: User):
    query = select(Task)
    if user.role != "admin":
        query = query.where(Task.owner_id == user.id)
    if status is not None:
        query = query.where(Task.status == status)
    return db.scalars(query.order_by(Task.id)).all()


def commit_change(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "Data violates database constraints"
        ) from None


def create_task(db: Session, payload: TaskInput, user: User):
    values = payload.model_dump()
    task = Task(owner_id=user.id, **values)
    db.add(task)
    commit_change(db)
    db.refresh(task)
    return task


def replace_task(
    db: Session, task_id: int, payload: TaskInput, user: User
):
    task = find_task(db, task_id, user)
    for field, value in payload.model_dump().items():
        setattr(task, field, value)
    task.updated_at = datetime.now(timezone.utc)
    commit_change(db)
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int, user: User):
    task = find_task(db, task_id, user)
    db.delete(task)
    commit_change(db)
