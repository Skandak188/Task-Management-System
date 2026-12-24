from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.models.user import User
from tms.services import sprint_service as service
from tms.schemas.sprint import SprintIn, SprintPatch

router=APIRouter(tags=['Sprint'])

@router.post('/sprints', status_code=201)
def create_sprint(data: SprintIn, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.create_sprint(data, db, user)

@router.get('/sprints')
def list_sprints(epic_id: int | None=None, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.list_sprints(epic_id, db, user)

@router.get('/sprints/{sid}')
def get_sprint(sid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.get_sprint(sid, db, user)

@router.patch('/sprints/{sid}')
def update_sprint(sid: int, data: SprintPatch, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.update_sprint(sid, data, db, user)

@router.delete('/sprints/{sid}', status_code=204)
def delete_sprint(sid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.delete_sprint(sid, db, user)
