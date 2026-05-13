from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ExerciseSet(Base):
    __tablename__ = "exercise_sets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    workout_session_id: Mapped[int] = mapped_column(ForeignKey("workout_sessions.id"), nullable=False)
    exercise_id: Mapped[int] = mapped_column(ForeignKey("exercises.id"), nullable=False)
    sets: Mapped[int] = mapped_column(nullable=False)
    reps: Mapped[int] = mapped_column(nullable=False)
    weight_kg: Mapped[float | None] = mapped_column()
    notes: Mapped[str | None] = mapped_column(Text)

    workout_session: Mapped["WorkoutSession"] = relationship(back_populates="exercise_sets")
    exercise: Mapped["Exercise"] = relationship(back_populates="sets")