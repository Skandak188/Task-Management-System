from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from tms.database.database_connection import get_db
from tms.repositories import user_repository
from tms.schemas.user import UserRegister, UserLogin, EmailVerificationRequest
from tms.services.auth_service import register_user, login_user
from tms.services.email_verification_service import verify_user_email, resend_verification_email

router=APIRouter(prefix='/auth',tags=['Authentication'])

@router.post('/register',status_code=201)
def register(data:UserRegister,db:Session=Depends(get_db)):
    return register_user(db,data)

@router.post('/verify-email')
def verify_email(data:EmailVerificationRequest,db:Session=Depends(get_db)):
    user=user_repository.get_by_email(db,str(data.email).strip().lower())
    if not user:raise HTTPException(400,'Invalid email or verification code.')
    verify_user_email(db,user.id,data.otp)
    return {'message':'Email verified. Your account is awaiting Manager approval.'}

@router.post('/resend-otp')
def resend_otp(email:str,db:Session=Depends(get_db)):
    user=user_repository.get_by_email(db,email.strip().lower())
    if not user:raise HTTPException(404,'Account not found.')
    resend_verification_email(db,user)
    return {'message':'Verification code sent.'}

@router.post('/login')
def login(data:UserLogin,db:Session=Depends(get_db)):
    return login_user(db,data)
