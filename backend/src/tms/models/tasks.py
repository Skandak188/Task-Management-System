
from datetime import datetime, timezone
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
    Integer,
    ForeignKey,
    DateTime,
    Numeric,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tms.database.base import Base

if TYPE_CHECKING:
    from tms.models.work_item import WorkItem
    from tms.models.user import User
    from tms.models.task_tags import TaskTag
    from tms.models.task_prs import TaskPR
    from tms.models.task_discussions import TaskDiscussion
    from tms.models.task_activities import TaskActivity

class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)

    story_id: Mapped[int] = mapped_column(
        ForeignKey("work_items.id"),
        nullable=False
    )

    parent_task_id: Mapped[int | None] = mapped_column(
        ForeignKey("tasks.id"),
        nullable=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    assigned_to: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    progress: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="Open",
        nullable=False
    )

    priority: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    estimated_hours: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        nullable=False
    )

    actual_hours: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships

    story: Mapped["WorkItem"] = relationship(
        back_populates="tasks",
        foreign_keys=[story_id]
    )

    assignee: Mapped["User"] = relationship(
        back_populates="assigned_tasks",
        foreign_keys=[assigned_to]
    )

    parent_task: Mapped["Task | None"] = relationship(
        back_populates="subtasks",
        remote_side=[id],
        foreign_keys=[parent_task_id]
    )

    subtasks: Mapped[list["Task"]] = relationship(
        back_populates="parent_task",
        foreign_keys=[parent_task_id], cascade="all, delete-orphan"
    )

    task_tags: Mapped[list["TaskTag"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )

    prs: Mapped[list["TaskPR"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )

    discussions: Mapped[list["TaskDiscussion"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )

    activities: Mapped[list["TaskActivity"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )