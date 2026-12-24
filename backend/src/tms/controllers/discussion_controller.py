from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.models.user import User
from tms.services import discussion_service as service
from tms.schemas.discussion import CommentIn, CommentPatch

router=APIRouter(tags=['Discussion'])

@router.post('/tasks/{tid}/comments', status_code=201)
def add_comment(tid: int, data: CommentIn, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.add_comment(tid, data, db, user)

@router.get('/tasks/{tid}/comments')
def comments(tid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.comments(tid, db, user)

@router.patch('/comments/{cid}')
def edit_comment(cid: int, data: CommentPatch, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.edit_comment(cid, data, db, user)

@router.delete('/comments/{cid}', status_code=204)
def delete_comment(cid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.delete_comment(cid, db, user)
