from app.exceptions import NotFoundError
from app.models.workout_session import WorkoutSession
from app.repositories.workout_session import AbstractWorkoutSessionRepository
from app.schemas.workout_session import WorkoutSessionCreate, WorkoutSessionUpdate


class WorkoutSessionService:
    def __init__(self, repository: AbstractWorkoutSessionRepository) -> None:
        self._repo = repository

    def get_all(self) -> list[WorkoutSession]:
        return self._repo.list_all()

    def get_by_id(self, session_id: int) -> WorkoutSession:
        session = self._repo.get_by_id(session_id)
        if session is None:
            raise NotFoundError("WorkoutSession", session_id)
        return session

    def create(self, data: WorkoutSessionCreate) -> WorkoutSession:
        return self._repo.save(WorkoutSession(**data.model_dump()))

    def update(self, session_id: int, data: WorkoutSessionUpdate) -> WorkoutSession:
        session = self.get_by_id(session_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(session, field, value)
        return self._repo.save(session)

    def delete(self, session_id: int) -> None:
        session = self.get_by_id(session_id)
        self._repo.delete(session)