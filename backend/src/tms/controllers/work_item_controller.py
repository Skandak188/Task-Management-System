
from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session


from tms.schemas.work_item import (
    WorkItemCreate,
    WorkItemUpdate,
    WorkItemResponse,
)
from tms.database.database_connection import get_db
from tms.core.dependencies import get_current_user
from tms.services import work_item_service


router = APIRouter(
    prefix="/work-items",
    tags=["Work Items"]
)


@router.post(
    "",
    response_model=WorkItemResponse,
    status_code=status.HTTP_201_CREATED
)
def create_work_item(
    data: WorkItemCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return work_item_service.create_work_item(
        db, data, current_user
    )


@router.get(
    "",
    response_model=list[WorkItemResponse]
)
def get_work_items(
    item_type: str | None = Query(
        default=None,
        pattern="^(epic|feature|story)$"
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return work_item_service.get_work_items(
        db, current_user, item_type
    )


@router.get(
    "/{work_item_id}",
    response_model=WorkItemResponse
)
def get_work_item(
    work_item_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return work_item_service.get_work_item(
        db, work_item_id, current_user
    )


@router.patch(
    "/{work_item_id}",
    response_model=WorkItemResponse
)
def update_work_item(
    work_item_id: int,
    data: WorkItemUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return work_item_service.update_work_item(
        db, work_item_id, data, current_user
    )


@router.delete(
    "/{work_item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_work_item(
    work_item_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    work_item_service.delete_work_item(
        db, work_item_id, current_user
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
