from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.models.user import User
from tms.services import task_service as service
from tms.schemas.task import TaskIn, TaskPatch

router=APIRouter(tags=['Task'])

@router.post('/tasks', status_code=201)
def create_task(data: TaskIn, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.create_task(data, db, user)

@router.get('/tasks')
def list_tasks(story_id: int | None=None, status: str | None=None, assigned_to: int | None=None, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.list_tasks(story_id, status, assigned_to, db, user)

@router.get('/tasks/{tid}')
def get_task(tid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.get_task(tid, db, user)

@router.patch('/tasks/{tid}')
def update_task(tid: int, data: TaskPatch, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.update_task(tid, data, db, user)

@router.delete('/tasks/{tid}', status_code=204)
def delete_task(tid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.delete_task(tid, db, user)

@router.get('/tasks/{tid}/activities')
def activities(tid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.activities(tid, db, user)

@router.get('/tasks/{tid}/effective-status')
def effective_task_status(tid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.effective_task_status(tid, db, user)
