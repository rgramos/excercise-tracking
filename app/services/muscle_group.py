from sqlalchemy.exc import IntegrityError

from app.exceptions import ConflictError, NotFoundError
from app.models.muscle_group import MuscleGroup
from app.repositories.muscle_group import AbstractMuscleGroupRepository
from app.schemas.muscle_group import MuscleGroupCreate, MuscleGroupUpdate


class MuscleGroupService:
    def __init__(self, repository: AbstractMuscleGroupRepository) -> None:
        self._repo = repository

    def get_all(self) -> list[MuscleGroup]:
        return self._repo.list_all()

    def get_by_id(self, muscle_group_id: int) -> MuscleGroup:
        group = self._repo.get_by_id(muscle_group_id)
        if group is None:
            raise NotFoundError("MuscleGroup", muscle_group_id)
        return group

    def create(self, data: MuscleGroupCreate) -> MuscleGroup:
        return self._repo.save(MuscleGroup(**data.model_dump()))

    def update(self, muscle_group_id: int, data: MuscleGroupUpdate) -> MuscleGroup:
        group = self.get_by_id(muscle_group_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(group, field, value)
        return self._repo.save(group)

    def delete(self, muscle_group_id: int) -> None:
        group = self.get_by_id(muscle_group_id)
        try:
            self._repo.delete(group)
        except IntegrityError:
            raise ConflictError("Cannot delete a muscle group that has exercises assigned to it")