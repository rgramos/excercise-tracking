from datetime import date as Date

from pydantic import BaseModel

from app.schemas.exercise_set import ExerciseSetOut


class WorkoutSessionBase(BaseModel):
    date: Date
    duration_minutes: int | None = None
    notes: str | None = None


class WorkoutSessionCreate(WorkoutSessionBase):
    pass


class WorkoutSessionUpdate(BaseModel):
    date: Date | None = None
    duration_minutes: int | None = None
    notes: str | None = None


class WorkoutSessionOut(WorkoutSessionBase):
    id: int
    quality_score: int | None = None
    exercise_sets: list[ExerciseSetOut] = []

    model_config = {"from_attributes": True}