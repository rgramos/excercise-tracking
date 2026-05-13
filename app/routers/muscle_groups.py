from fastapi import APIRouter, Depends, status

from app.dependencies import get_muscle_group_service
from app.schemas.muscle_group import MuscleGroupCreate, MuscleGroupOut, MuscleGroupUpdate
from app.services.muscle_group import MuscleGroupService

router = APIRouter(prefix="/muscle-groups", tags=["Muscle Groups"])


@router.get("/", response_model=list[MuscleGroupOut])
def list_muscle_groups(service: MuscleGroupService = Depends(get_muscle_group_service)):
    return service.get_all()


@router.get("/{muscle_group_id}", response_model=MuscleGroupOut)
def get_muscle_group(muscle_group_id: int, service: MuscleGroupService = Depends(get_muscle_group_service)):
    return service.get_by_id(muscle_group_id)


@router.post("/", response_model=MuscleGroupOut, status_code=status.HTTP_201_CREATED)
def create_muscle_group(
    payload: MuscleGroupCreate, service: MuscleGroupService = Depends(get_muscle_group_service)
):
    return service.create(payload)


@router.patch("/{muscle_group_id}", response_model=MuscleGroupOut)
def update_muscle_group(
    muscle_group_id: int,
    payload: MuscleGroupUpdate,
    service: MuscleGroupService = Depends(get_muscle_group_service),
):
    return service.update(muscle_group_id, payload)


@router.delete("/{muscle_group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_muscle_group(
    muscle_group_id: int, service: MuscleGroupService = Depends(get_muscle_group_service)
):
    service.delete(muscle_group_id)