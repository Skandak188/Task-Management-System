
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tms.database.base import Base

if TYPE_CHECKING:
    from tms.models.tasks import Task
    from tms.models.user import User
    from tms.models.discussion_attachments import DiscussionAttachment


class TaskDiscussion(Base):
    __tablename__ = "task_discussions"

    id: Mapped[int] = mapped_column(primary_key=True)

    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id"),
        nullable=False
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    parent_comment_id: Mapped[int | None] = mapped_column(
        ForeignKey("task_discussions.id"),
        nullable=True
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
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

    task: Mapped["Task"] = relationship(
        back_populates="discussions"
    )

    user: Mapped["User"] = relationship()

    parent_comment: Mapped["TaskDiscussion | None"] = relationship(
        back_populates="replies",
        remote_side=[id]
    )

    replies: Mapped[list["TaskDiscussion"]] = relationship(
        back_populates="parent_comment", cascade="all, delete-orphan"
    )

    attachments: Mapped[list["DiscussionAttachment"]] = relationship(
        back_populates="discussion", cascade="all, delete-orphan"
    )
