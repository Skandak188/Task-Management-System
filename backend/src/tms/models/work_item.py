
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
    Integer,
    ForeignKey,
    DateTime,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tms.database.base import Base

if TYPE_CHECKING:
    from tms.models.sprints import Sprint
    from tms.models.tasks import Task
    from tms.models.user import User


class WorkItem(Base):
    __tablename__ = "work_items"

    id: Mapped[int] = mapped_column(primary_key=True)

    type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("work_items.id"),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="Open"
    )

    assigned_to: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    priority: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    sprint_id: Mapped[int | None] = mapped_column(
        ForeignKey("sprints.id"),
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

    sprint: Mapped["Sprint | None"] = relationship(
        back_populates="stories",
        foreign_keys=[sprint_id]
    )

    parent: Mapped["WorkItem | None"] = relationship(
        back_populates="children",
        remote_side=[id]
    )

    children: Mapped[list["WorkItem"]] = relationship(
        back_populates="parent"
    )

    tasks: Mapped[list["Task"]] = relationship(
        back_populates="story",
        foreign_keys="Task.story_id"
    )

    assignee: Mapped["User | None"] = relationship(
        back_populates="assigned_work_items",
        foreign_keys=[assigned_to]
    )