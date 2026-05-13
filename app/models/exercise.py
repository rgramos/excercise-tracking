from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Exercise(Base):
    __tablename__ = "exercises"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    muscle_group_id: Mapped[int | None] = mapped_column(ForeignKey("muscle_groups.id"))
    description: Mapped[str | None] = mapped_column(Text)

    muscle_group: Mapped["MuscleGroup | None"] = relationship(back_populates="exercises")
    sets: Mapped[list["ExerciseSet"]] = relationship(back_populates="exercise")