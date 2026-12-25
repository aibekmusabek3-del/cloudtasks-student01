from app.api.dependencies import CurrentUser
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Path, Response
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.task import TaskInput, TaskOut
from app.services import tasks as service
router = APIRouter(prefix='/tasks', tags=['Tasks'])
DB = Annotated[Session, Depends(get_db)]
TaskId = Annotated[int, Path(gt=0)]
not_found = {404: {'description': 'Задача не найдена'}}
conflict = {409: {'description': 'Нарушение ограничений БД'}}
demo_missing = {503: {'description': 'Учебный профиль отсутствует'}}

@router.get('', response_model=list[TaskOut])
def list_tasks(db: DB, user: CurrentUser, status: Literal['new', 'in_progress', 'done'] | None=None):
    return service.list_tasks(db, status, user)

@router.post('', response_model=TaskOut, status_code=201, responses={**conflict, **demo_missing})
def create_task(payload: TaskInput, db: DB, user: CurrentUser):
    return service.create_task(db, payload, user)

@router.get('/{task_id}', response_model=TaskOut, responses=not_found)
def read_task(task_id: TaskId, db: DB, user: CurrentUser):
    return service.find_task(db, task_id, user)

@router.put('/{task_id}', response_model=TaskOut, responses={**not_found, **conflict})
def replace_task(task_id: TaskId, payload: TaskInput, db: DB, user: CurrentUser):
    return service.replace_task(db, task_id, payload, user)

@router.delete('/{task_id}', status_code=204, response_class=Response, responses={**not_found, **conflict})
def delete_task(task_id: TaskId, db: DB, user: CurrentUser) -> Response:
    service.delete_task(db, task_id, user)
    return Response(status_code=204)
