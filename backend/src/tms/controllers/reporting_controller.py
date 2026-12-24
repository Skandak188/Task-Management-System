from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.models.user import User
from tms.services import reporting_service as service

router=APIRouter(tags=['Reporting'])

@router.get('/work-items/{wid}/progress')
def work_item_progress(wid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.work_item_progress(wid, db, user)

@router.get('/work-items/{wid}/sprint-history')
def sprint_history(wid: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.sprint_history(wid, db, user)
