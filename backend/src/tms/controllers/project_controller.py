from fastapi import APIRouter
from .sprint_controller import router as sprint_router
from .task_controller import router as task_router
from .discussion_controller import router as discussion_router
from .task_pr_controller import router as task_pr_router
from .tag_controller import router as tag_router
from .attachment_controller import router as attachment_router
from .reporting_controller import router as reporting_router
from .dashboard_controller import router as dashboard_router

router=APIRouter()
router.include_router(sprint_router)
router.include_router(task_router)
router.include_router(discussion_router)
router.include_router(task_pr_router)
router.include_router(tag_router)
router.include_router(attachment_router)
router.include_router(reporting_router)
router.include_router(dashboard_router)
