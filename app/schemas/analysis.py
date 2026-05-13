from enum import Enum

from pydantic import BaseModel


class TrainingGoal(str, Enum):
    strength = "strength"
    hypertrophy = "hypertrophy"
    endurance = "endurance"
    power = "power"


class ExerciseStatus(str, Enum):
    progressing = "progressing"
    maintaining = "maintaining"
    stagnating = "stagnating"
    declining = "declining"
    insufficient_data = "insufficient_data"


class RecommendationOut(BaseModel):
    exercise_id: int
    exercise_name: str
    goal: TrainingGoal
    recommended_sets: int
    recommended_reps: int
    recommended_weight_kg: float
    reasoning: str


class ExercisePerformanceOut(BaseModel):
    exercise_id: int
    exercise_name: str
    status: ExerciseStatus
    sessions_count: int
    progression_kg_per_session: float | None
    estimated_1rm_kg: float | None
    last_weight_kg: float | None
    suggestion: str


class PerformanceReportOut(BaseModel):
    period_days: int
    sessions_analyzed: int
    exercises_tracked: int
    exercises: list[ExercisePerformanceOut]
    overall_assessment: str
    highlights: list[str]
    concerns: list[str]


class SessionRating(str, Enum):
    excellent = "excellent"
    good = "good"
    fair = "fair"
    poor = "poor"


class SessionQualityReportOut(BaseModel):
    session_id: int
    session_date: str
    quality_score: int
    overall_rating: SessionRating
    positives: list[str]
    negatives: list[str]
    key_observations: list[str]
    summary: str