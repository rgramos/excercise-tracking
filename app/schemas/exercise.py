from pydantic import BaseModel

from app.schemas.muscle_group import MuscleGroupOut


class ExerciseBase(BaseModel):
    name: str
    muscle_group_id: int | None = None
    description: str | None = None


class ExerciseCreate(ExerciseBase):
    pass


class ExerciseUpdate(BaseModel):
    name: str | None = None
    muscle_group_id: int | None = None
    description: str | None = None


class ExerciseOut(ExerciseBase):
    id: int
    muscle_group: MuscleGroupOut | None = None

    model_config = {"from_attributes": True}