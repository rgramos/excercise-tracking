from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile

from app.dependencies import get_recommendation_service
from app.schemas.analysis import PerformanceReportOut, RecommendationOut, SessionQualityReportOut, TrainingGoal
from app.services.recommendation import RecommendationService

router = APIRouter(prefix="/analysis", tags=["Analysis"])

_ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}


@router.get("/exercises/{exercise_id}/recommendation", response_model=RecommendationOut)
def get_recommendation(
    exercise_id: int,
    goal: TrainingGoal,
    service: RecommendationService = Depends(get_recommendation_service),
):
    return service.recommend(exercise_id, goal)


@router.get("/performance/report", response_model=PerformanceReportOut)
def get_performance_report(
    days: int = Query(default=90, ge=7, le=365, description="Number of days to analyze"),
    service: RecommendationService = Depends(get_recommendation_service),
):
    return service.build_performance_report(days)


@router.post("/sessions/{session_id}/quality", response_model=SessionQualityReportOut)
async def analyze_session_quality(
    session_id: int,
    photos: list[UploadFile] = File(default=[]),
    service: RecommendationService = Depends(get_recommendation_service),
):
    images: list[tuple[str, bytes]] = []
    for photo in photos:
        media_type = photo.content_type or "image/jpeg"
        if media_type not in _ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=422,
                detail=f"Unsupported file type '{media_type}'. Allowed: jpeg, png, gif, webp.",
            )
        images.append((media_type, await photo.read()))
    return service.analyze_session_quality(session_id, images)