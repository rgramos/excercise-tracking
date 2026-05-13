from abc import abstractmethod
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.exercise_set import ExerciseSet
from app.models.workout_session import WorkoutSession
from app.repositories.base import AbstractRepository, SQLAlchemyRepository


class AbstractWorkoutSessionRepository(AbstractRepository[WorkoutSession]):
    @abstractmethod
    def list_recent(self, days: int) -> list[WorkoutSession]: ...

    @abstractmethod
    def update_quality_score(self, session_id: int, score: int) -> None: ...


class SQLAlchemyWorkoutSessionRepository(
    SQLAlchemyRepository[WorkoutSession], AbstractWorkoutSessionRepository
):
    model = WorkoutSession

    def _eager_query(self):
        return select(WorkoutSession).options(
            selectinload(WorkoutSession.exercise_sets).selectinload(ExerciseSet.exercise)
        )

    def get_by_id(self, id: int) -> WorkoutSession | None:
        return self.db.execute(
            self._eager_query().where(WorkoutSession.id == id)
        ).scalar_one_or_none()

    def list_all(self) -> list[WorkoutSession]:
        return list(self.db.execute(self._eager_query()).scalars().all())

    def list_recent(self, days: int) -> list[WorkoutSession]:
        cutoff = date.today() - timedelta(days=days)
        return list(
            self.db.execute(
                self._eager_query().where(WorkoutSession.date >= cutoff)
            ).scalars().all()
        )

    def update_quality_score(self, session_id: int, score: int) -> None:
        session = self.db.execute(
            select(WorkoutSession).where(WorkoutSession.id == session_id)
        ).scalar_one_or_none()
        if session:
            session.quality_score = score
            self.db.commit()

    def save(self, instance: WorkoutSession) -> WorkoutSession:
        self.db.add(instance)
        self.db.flush()
        instance_id = instance.id
        self.db.commit()
        return self.get_by_id(instance_id)