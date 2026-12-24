
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tms.database.base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tms.models.tasks import Task
    from tms.models.tags import Tag


class TaskTag(Base):
    __tablename__ = "task_tags"

    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id"),
        primary_key=True
    )

    tag_id: Mapped[int] = mapped_column(
        ForeignKey("tags.id"),
        primary_key=True
    )

    task: Mapped["Task"] = relationship(
        back_populates="task_tags"
    )

    tag: Mapped["Tag"] = relationship(
        back_populates="task_tags"
    )
