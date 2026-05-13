from fastapi import APIRouter, Depends, status

from app.dependencies import get_exercise_set_service
from app.schemas.exercise_set import ExerciseSetCreate, ExerciseSetOut, ExerciseSetUpdate
from app.services.exercise_set import ExerciseSetService

router = APIRouter(prefix="/workout-sessions/{session_id}/sets", tags=["Exercise Sets"])


@router.get("/", response_model=list[ExerciseSetOut])
def list_sets(session_id: int, service: ExerciseSetService = Depends(get_exercise_set_service)):
    return service.list_by_session(session_id)


@router.get("/{set_id}", response_model=ExerciseSetOut)
def get_set(session_id: int, set_id: int, service: ExerciseSetService = Depends(get_exercise_set_service)):
    return service.get_by_session_and_id(session_id, set_id)


@router.post("/", response_model=ExerciseSetOut, status_code=status.HTTP_201_CREATED)
def create_set(
    session_id: int,
    payload: ExerciseSetCreate,
    service: ExerciseSetService = Depends(get_exercise_set_service),
):
    return service.create(session_id, payload)


@router.patch("/{set_id}", response_model=ExerciseSetOut)
def update_set(
    session_id: int,
    set_id: int,
    payload: ExerciseSetUpdate,
    service: ExerciseSetService = Depends(get_exercise_set_service),
):
    return service.update(session_id, set_id, payload)


@router.delete("/{set_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_set(
    session_id: int, set_id: int, service: ExerciseSetService = Depends(get_exercise_set_service)
):
    service.delete(session_id, set_id)