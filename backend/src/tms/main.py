
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from tms.database.database_connection import get_db
from tms.controllers import (
    auth_controller,
    user_controller,
    work_item_controller,
    project_controller,
)

app = FastAPI(
    title="Task Management System",
    description="TMS4 Backend API",
    version="1.0.0",
)

# Register routers
app.include_router(auth_controller.router)
app.include_router(user_controller.router)
app.include_router(work_item_controller.router)
app.include_router(project_controller.router)


@app.get("/")
def root():
    return {"message": "TMS4 API is running"}


@app.get("/db-check")
def db_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "connected"}
