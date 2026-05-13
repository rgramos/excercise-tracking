from app.exceptions import NotFoundError
from app.models.exercise import Exercise
from app.repositories.exercise import AbstractExerciseRepository
from app.schemas.exercise import ExerciseCreate, ExerciseUpdate


class ExerciseService:
    def __init__(self, repository: AbstractExerciseRepository) -> None:
        self._repo = repository

    def get_all(self) -> list[Exercise]:
        return self._repo.list_all()

    def get_by_id(self, exercise_id: int) -> Exercise:
        exercise = self._repo.get_by_id(exercise_id)
        if exercise is None:
            raise NotFoundError("Exercise", exercise_id)
        return exercise

    def create(self, data: ExerciseCreate) -> Exercise:
        return self._repo.save(Exercise(**data.model_dump()))

    def update(self, exercise_id: int, data: ExerciseUpdate) -> Exercise:
        exercise = self.get_by_id(exercise_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(exercise, field, value)
        return self._repo.save(exercise)

    def delete(self, exercise_id: int) -> None:
        exercise = self.get_by_id(exercise_id)
        self._repo.delete(exercise)