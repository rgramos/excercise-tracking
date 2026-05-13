from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.requests import Request

from app.exceptions import ConflictError, NotFoundError
from app.routers import exercises, workout_sessions, exercise_sets, muscle_groups, body_measurements, analysis

app = FastAPI(title="Exercise Tracking API")

app.include_router(muscle_groups.router)
app.include_router(exercises.router)
app.include_router(workout_sessions.router)
app.include_router(exercise_sets.router)
app.include_router(body_measurements.router)
app.include_router(analysis.router)


@app.exception_handler(NotFoundError)
def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": f"{exc.entity} with id {exc.id} not found"},
    )


@app.exception_handler(ConflictError)
def conflict_handler(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": exc.detail})