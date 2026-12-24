from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.models.user import User
from tms.services import dashboard_service as service

router=APIRouter(tags=['Dashboard'])

@router.get('/dashboards/summary')
def dashboard(db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.dashboard(db, user)

@router.get('/dashboards/employees')
def employee_summaries(db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.employee_summaries(db, user)

@router.get('/dashboards/employees/{employee_id}')
def employee_summary(employee_id: int, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return service.employee_summary(employee_id, db, user)
