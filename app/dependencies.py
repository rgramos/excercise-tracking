from fastapi import Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.repositories.body_measurement import SQLAlchemyBodyMeasurementRepository
from app.repositories.exercise import SQLAlchemyExerciseRepository
from app.repositories.exercise_set import SQLAlchemyExerciseSetRepository
from app.repositories.muscle_group import SQLAlchemyMuscleGroupRepository
from app.repositories.workout_session import SQLAlchemyWorkoutSessionRepository
from app.services.analysis import AnalysisService
from app.services.body_measurement import BodyMeasurementService
from app.services.exercise import ExerciseService
from app.services.exercise_set import ExerciseSetService
from app.services.muscle_group import MuscleGroupService
from app.services.recommendation import RecommendationService
from app.services.workout_session import WorkoutSessionService


def get_muscle_group_service(db: Session = Depends(get_db)) -> MuscleGroupService:
    return MuscleGroupService(SQLAlchemyMuscleGroupRepository(db))


def get_exercise_service(db: Session = Depends(get_db)) -> ExerciseService:
    return ExerciseService(SQLAlchemyExerciseRepository(db))


def get_workout_session_service(db: Session = Depends(get_db)) -> WorkoutSessionService:
    return WorkoutSessionService(SQLAlchemyWorkoutSessionRepository(db))


def get_exercise_set_service(db: Session = Depends(get_db)) -> ExerciseSetService:
    return ExerciseSetService(
        SQLAlchemyExerciseSetRepository(db),
        SQLAlchemyWorkoutSessionRepository(db),
        SQLAlchemyExerciseRepository(db),
    )


def get_body_measurement_service(db: Session = Depends(get_db)) -> BodyMeasurementService:
    return BodyMeasurementService(SQLAlchemyBodyMeasurementRepository(db))


def get_analysis_service(db: Session = Depends(get_db)) -> AnalysisService:
    return AnalysisService(
        set_repository=SQLAlchemyExerciseSetRepository(db),
        exercise_repository=SQLAlchemyExerciseRepository(db),
        session_repository=SQLAlchemyWorkoutSessionRepository(db),
    )


def get_recommendation_service(
    analysis_service: AnalysisService = Depends(get_analysis_service),
) -> RecommendationService:
    return RecommendationService(analysis_service, settings.anthropic_api_key)