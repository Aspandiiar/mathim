
from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    Integer,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Lesson(Base):
    __tablename__ = "lessons"

    __table_args__ = (
        UniqueConstraint(
            "course_id",
            "position",
            name="uq_lesson_course_position"
        ),
        CheckConstraint(
            "position > 0",
            name="ck_lesson_position_positive"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    course: Mapped["Course"] = relationship(
        back_populates="lessons"
    )
