from app.models.muscle_group import MuscleGroup
from app.repositories.base import AbstractRepository, SQLAlchemyRepository


class AbstractMuscleGroupRepository(AbstractRepository[MuscleGroup]):
    pass


class SQLAlchemyMuscleGroupRepository(SQLAlchemyRepository[MuscleGroup], AbstractMuscleGroupRepository):
    model = MuscleGroup