from fastapi import APIRouter, Depends, status

from app.dependencies import get_exercise_service
from app.schemas.exercise import ExerciseCreate, ExerciseOut, ExerciseUpdate
from app.services.exercise import ExerciseService

router = APIRouter(prefix="/exercises", tags=["Exercises"])


@router.get("/", response_model=list[ExerciseOut])
def list_exercises(service: ExerciseService = Depends(get_exercise_service)):
    return service.get_all()


@router.get("/{exercise_id}", response_model=ExerciseOut)
def get_exercise(exercise_id: int, service: ExerciseService = Depends(get_exercise_service)):
    return service.get_by_id(exercise_id)


@router.post("/", response_model=ExerciseOut, status_code=status.HTTP_201_CREATED)
def create_exercise(payload: ExerciseCreate, service: ExerciseService = Depends(get_exercise_service)):
    return service.create(payload)


@router.patch("/{exercise_id}", response_model=ExerciseOut)
def update_exercise(
    exercise_id: int,
    payload: ExerciseUpdate,
    service: ExerciseService = Depends(get_exercise_service),
):
    return service.update(exercise_id, payload)


@router.delete("/{exercise_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exercise(exercise_id: int, service: ExerciseService = Depends(get_exercise_service)):
    service.delete(exercise_id)