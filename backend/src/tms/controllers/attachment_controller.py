from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.models.user import User
from tms.services import attachment_service as service

router=APIRouter(tags=['Attachment'])

@router.post('/comments/{cid}/attachments', status_code=201)
async def upload_attachment(cid: int, file: UploadFile=File(...), db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return await service.upload_attachment(cid, file, db, user)

@router.get('/comments/{cid}/attachments')
def list_attachments(cid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.list_attachments(cid, db, user)

@router.delete('/attachments/{aid}', status_code=204)
def delete_attachment(aid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.delete_attachment(aid, db, user)

@router.get('/attachments/{aid}')
def download_attachment(aid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.download_attachment(aid, db, user)
