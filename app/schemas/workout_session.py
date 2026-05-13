from datetime import date

from pydantic import BaseModel

from app.schemas.exercise_set import ExerciseSetOut


class WorkoutSessionBase(BaseModel):
    date: date
    duration_minutes: int | None = None
    notes: str | None = None


class WorkoutSessionCreate(WorkoutSessionBase):
    pass


class WorkoutSessionUpdate(BaseModel):
    date: date | None = None
    duration_minutes: int | None = None
    notes: str | None = None


class WorkoutSessionOut(WorkoutSessionBase):
    id: int
    quality_score: int | None = None
    exercise_sets: list[ExerciseSetOut] = []

    model_config = {"from_attributes": True}