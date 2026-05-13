from pydantic import BaseModel

from app.schemas.exercise import ExerciseOut


class ExerciseSetBase(BaseModel):
    exercise_id: int
    sets: int
    reps: int
    weight_kg: float | None = None
    notes: str | None = None


class ExerciseSetCreate(ExerciseSetBase):
    pass


class ExerciseSetUpdate(BaseModel):
    exercise_id: int | None = None
    sets: int | None = None
    reps: int | None = None
    weight_kg: float | None = None
    notes: str | None = None


class ExerciseSetOut(ExerciseSetBase):
    id: int
    workout_session_id: int
    exercise: ExerciseOut

    model_config = {"from_attributes": True}