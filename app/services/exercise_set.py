from app.exceptions import NotFoundError
from app.models.exercise_set import ExerciseSet
from app.repositories.exercise import AbstractExerciseRepository
from app.repositories.exercise_set import AbstractExerciseSetRepository
from app.repositories.workout_session import AbstractWorkoutSessionRepository
from app.schemas.exercise_set import ExerciseSetCreate, ExerciseSetUpdate


class ExerciseSetService:
    def __init__(
        self,
        set_repository: AbstractExerciseSetRepository,
        session_repository: AbstractWorkoutSessionRepository,
        exercise_repository: AbstractExerciseRepository,
    ) -> None:
        self._sets = set_repository
        self._sessions = session_repository
        self._exercises = exercise_repository

    def _ensure_session_exists(self, session_id: int) -> None:
        if self._sessions.get_by_id(session_id) is None:
            raise NotFoundError("WorkoutSession", session_id)

    def _ensure_exercise_exists(self, exercise_id: int) -> None:
        if self._exercises.get_by_id(exercise_id) is None:
            raise NotFoundError("Exercise", exercise_id)

    def list_by_session(self, session_id: int) -> list[ExerciseSet]:
        self._ensure_session_exists(session_id)
        return self._sets.list_by_session(session_id)

    def get_by_session_and_id(self, session_id: int, set_id: int) -> ExerciseSet:
        exercise_set = self._sets.get_by_session_and_id(session_id, set_id)
        if exercise_set is None:
            raise NotFoundError("ExerciseSet", set_id)
        return exercise_set

    def create(self, session_id: int, data: ExerciseSetCreate) -> ExerciseSet:
        self._ensure_session_exists(session_id)
        self._ensure_exercise_exists(data.exercise_id)
        return self._sets.save(ExerciseSet(workout_session_id=session_id, **data.model_dump()))

    def update(self, session_id: int, set_id: int, data: ExerciseSetUpdate) -> ExerciseSet:
        exercise_set = self.get_by_session_and_id(session_id, set_id)
        updates = data.model_dump(exclude_unset=True)
        if "exercise_id" in updates:
            self._ensure_exercise_exists(updates["exercise_id"])
        for field, value in updates.items():
            setattr(exercise_set, field, value)
        return self._sets.save(exercise_set)

    def delete(self, session_id: int, set_id: int) -> None:
        exercise_set = self.get_by_session_and_id(session_id, set_id)
        self._sets.delete(exercise_set)