from abc import abstractmethod

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.exercise import Exercise
from app.models.exercise_set import ExerciseSet
from app.models.workout_session import WorkoutSession
from app.repositories.base import AbstractRepository, SQLAlchemyRepository


class AbstractExerciseSetRepository(AbstractRepository[ExerciseSet]):
    @abstractmethod
    def list_by_session(self, session_id: int) -> list[ExerciseSet]: ...

    @abstractmethod
    def get_by_session_and_id(self, session_id: int, set_id: int) -> ExerciseSet | None: ...

    @abstractmethod
    def list_by_exercise(self, exercise_id: int, limit: int = 20) -> list[ExerciseSet]: ...


class SQLAlchemyExerciseSetRepository(
    SQLAlchemyRepository[ExerciseSet], AbstractExerciseSetRepository
):
    model = ExerciseSet

    def _eager_query(self):
        return select(ExerciseSet).options(
            selectinload(ExerciseSet.exercise),
            selectinload(ExerciseSet.workout_session),
        )

    def get_by_id(self, id: int) -> ExerciseSet | None:
        return self.db.execute(
            self._eager_query().where(ExerciseSet.id == id)
        ).scalar_one_or_none()

    def list_by_session(self, session_id: int) -> list[ExerciseSet]:
        return list(
            self.db.execute(
                self._eager_query().where(ExerciseSet.workout_session_id == session_id)
            ).scalars().all()
        )

    def get_by_session_and_id(self, session_id: int, set_id: int) -> ExerciseSet | None:
        return self.db.execute(
            self._eager_query().where(
                ExerciseSet.workout_session_id == session_id,
                ExerciseSet.id == set_id,
            )
        ).scalar_one_or_none()

    def list_by_exercise(self, exercise_id: int, limit: int = 20) -> list[ExerciseSet]:
        return list(
            self.db.execute(
                self._eager_query()
                .where(ExerciseSet.exercise_id == exercise_id)
                .order_by(ExerciseSet.id.desc())
                .limit(limit)
            ).scalars().all()
        )

    def save(self, instance: ExerciseSet) -> ExerciseSet:
        self.db.add(instance)
        self.db.flush()
        session_id = instance.workout_session_id
        set_id = instance.id
        self.db.commit()
        return self.get_by_session_and_id(session_id, set_id)