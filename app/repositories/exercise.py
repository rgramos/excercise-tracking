from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.exercise import Exercise
from app.repositories.base import AbstractRepository, SQLAlchemyRepository


class AbstractExerciseRepository(AbstractRepository[Exercise]):
    pass


class SQLAlchemyExerciseRepository(SQLAlchemyRepository[Exercise], AbstractExerciseRepository):
    model = Exercise

    def _eager_query(self):
        return select(Exercise).options(selectinload(Exercise.muscle_group))

    def get_by_id(self, id: int) -> Exercise | None:
        return self.db.execute(
            self._eager_query().where(Exercise.id == id)
        ).scalar_one_or_none()

    def list_all(self) -> list[Exercise]:
        return list(self.db.execute(self._eager_query()).scalars().all())