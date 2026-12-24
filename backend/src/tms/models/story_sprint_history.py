from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tms.database.base import Base

if TYPE_CHECKING:
    from tms.models.work_item import WorkItem
    from tms.models.sprints import Sprint
    from tms.models.user import User


class StorySprintHistory(Base):
    __tablename__ = "story_sprint_history"

    id: Mapped[int] = mapped_column(primary_key=True)

    story_id: Mapped[int] = mapped_column(
        ForeignKey("work_items.id"),
        nullable=False
    )

    sprint_id: Mapped[int] = mapped_column(
        ForeignKey("sprints.id"),
        nullable=False
    )

    changed_by_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    removed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationships

    story: Mapped["WorkItem"] = relationship(
        foreign_keys=[story_id]
    )

    sprint: Mapped["Sprint"] = relationship(
        foreign_keys=[sprint_id]
    )

    changed_by: Mapped["User"] = relationship(
        foreign_keys=[changed_by_id]
    )