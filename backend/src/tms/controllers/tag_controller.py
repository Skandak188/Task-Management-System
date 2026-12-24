from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.models.user import User
from tms.services import tag_service as service
from tms.schemas.tag import TagIn, TagAttach

router=APIRouter(tags=['Tag'])

@router.post('/tags', status_code=201)
def create_tag(data: TagIn, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.create_tag(data, db, user)

@router.get('/tags')
def list_tags(db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.list_tags(db, user)

@router.patch('/tags/{tag_id}')
def update_tag(tag_id: int, data: TagIn, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.update_tag(tag_id, data, db, user)

@router.delete('/tags/{tag_id}', status_code=204)
def delete_tag(tag_id: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.delete_tag(tag_id, db, user)

@router.post('/tasks/{tid}/tags', status_code=201)
def attach_tag(tid: int, data: TagAttach, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.attach_tag(tid, data, db, user)

@router.delete('/tasks/{tid}/tags/{tag_id}', status_code=204)
def detach_tag(tid: int, tag_id: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.detach_tag(tid, tag_id, db, user)

@router.get('/tasks/{tid}/tags')
def list_task_tags(tid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.list_task_tags(tid, db, user)
