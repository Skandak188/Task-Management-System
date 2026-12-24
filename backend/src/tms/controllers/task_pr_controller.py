from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.models.user import User
from tms.services import task_pr_service as service
from tms.schemas.task_pr import PRIn

router=APIRouter(tags=['Task Pr'])

@router.post('/tasks/{tid}/prs', status_code=201)
def add_pr(tid: int, data: PRIn, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.add_pr(tid, data, db, user)

@router.get('/tasks/{tid}/prs')
def list_prs(tid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.list_prs(tid, db, user)

@router.delete('/prs/{pid}', status_code=204)
def delete_pr(pid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.delete_pr(pid, db, user)

@router.patch('/prs/{pid}')
def update_pr(pid: int, data: PRIn, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.update_pr(pid, data, db, user)
