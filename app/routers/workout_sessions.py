from fastapi import APIRouter, Depends, status

from app.dependencies import get_workout_session_service
from app.schemas.workout_session import WorkoutSessionCreate, WorkoutSessionOut, WorkoutSessionUpdate
from app.services.workout_session import WorkoutSessionService

router = APIRouter(prefix="/workout-sessions", tags=["Workout Sessions"])


@router.get("/", response_model=list[WorkoutSessionOut])
def list_workout_sessions(service: WorkoutSessionService = Depends(get_workout_session_service)):
    return service.get_all()


@router.get("/{session_id}", response_model=WorkoutSessionOut)
def get_workout_session(session_id: int, service: WorkoutSessionService = Depends(get_workout_session_service)):
    return service.get_by_id(session_id)


@router.post("/", response_model=WorkoutSessionOut, status_code=status.HTTP_201_CREATED)
def create_workout_session(
    payload: WorkoutSessionCreate,
    service: WorkoutSessionService = Depends(get_workout_session_service),
):
    return service.create(payload)


@router.patch("/{session_id}", response_model=WorkoutSessionOut)
def update_workout_session(
    session_id: int,
    payload: WorkoutSessionUpdate,
    service: WorkoutSessionService = Depends(get_workout_session_service),
):
    return service.update(session_id, payload)


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workout_session(
    session_id: int, service: WorkoutSessionService = Depends(get_workout_session_service)
):
    service.delete(session_id)