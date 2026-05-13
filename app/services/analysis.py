from dataclasses import dataclass, field

from app.exceptions import NotFoundError
from app.models.exercise_set import ExerciseSet
from app.repositories.exercise import AbstractExerciseRepository
from app.repositories.exercise_set import AbstractExerciseSetRepository
from app.repositories.workout_session import AbstractWorkoutSessionRepository


@dataclass
class ExerciseContext:
    exercise_id: int
    exercise_name: str
    sessions_analyzed: int
    estimated_1rm_kg: float | None
    last_weight_kg: float | None
    last_reps: int | None
    last_sets: int | None
    progression_kg_per_session: float | None
    recent_history: list[dict] = field(default_factory=list)


@dataclass
class ExercisePerformanceData:
    exercise_id: int
    exercise_name: str
    status: str
    sessions_count: int
    progression_kg_per_session: float | None
    estimated_1rm_kg: float | None
    last_weight_kg: float | None
    suggestion: str


@dataclass
class SessionContext:
    session_id: int
    session_date: str
    duration_minutes: int | None
    notes: str | None
    exercise_entries: list[dict]
    total_volume_kg: float


@dataclass
class PerformanceOverview:
    period_days: int
    sessions_analyzed: int
    exercises_tracked: int
    exercise_data: list[ExercisePerformanceData]


def _epley_1rm(weight_kg: float, reps: int) -> float:
    return weight_kg * (1 + reps / 30)


def _linear_slope(values: list[float]) -> float | None:
    n = len(values)
    if n < 2:
        return None
    xs = list(range(n))
    mean_x = sum(xs) / n
    mean_y = sum(values) / n
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, values))
    denominator = sum((x - mean_x) ** 2 for x in xs)
    return numerator / denominator if denominator != 0 else 0.0


def _exercise_status_and_suggestion(
    session_weights: list[float],
    session_1rms: list[float],
) -> tuple[str, str]:
    """Determine status and suggestion from chronological session data."""
    n = len(session_weights)
    if n < 2:
        return "insufficient_data", "Need at least 2 sessions to assess progress."

    # Stagnation: last 3 sessions within 1.5 kg of each other
    recent = session_weights[-3:] if n >= 3 else session_weights
    if len(recent) >= 3 and (max(recent) - min(recent)) < 1.5:
        return (
            "stagnating",
            f"Stuck at ~{recent[-1]:.1f} kg for {len(recent)} sessions. "
            "Try a 2.5 kg increase next session.",
        )

    slope = _linear_slope(session_1rms)
    if slope is None:
        return "insufficient_data", "Need more sessions to assess progress."

    if slope >= 0.5:
        return "progressing", "1RM is trending upward — keep applying progressive overload."
    if slope <= -0.5:
        return "declining", "Strength is declining. Consider a deload week and check recovery."
    return "maintaining", "Performance is stable. A 2.5 kg increase could stimulate new progress."


class AnalysisService:
    def __init__(
        self,
        set_repository: AbstractExerciseSetRepository,
        exercise_repository: AbstractExerciseRepository,
        session_repository: AbstractWorkoutSessionRepository | None = None,
    ) -> None:
        self._sets = set_repository
        self._exercises = exercise_repository
        self._sessions = session_repository

    def build_context(self, exercise_id: int) -> ExerciseContext:
        exercise = self._exercises.get_by_id(exercise_id)
        if exercise is None:
            raise NotFoundError("Exercise", exercise_id)

        recent_sets = self._sets.list_by_exercise(exercise_id, limit=20)

        if not recent_sets:
            return ExerciseContext(
                exercise_id=exercise_id,
                exercise_name=exercise.name,
                sessions_analyzed=0,
                estimated_1rm_kg=None,
                last_weight_kg=None,
                last_reps=None,
                last_sets=None,
                progression_kg_per_session=None,
            )

        # Group sets by session date (sets are ordered newest first)
        session_map: dict = {}
        for s in recent_sets:
            date_key = s.workout_session.date.isoformat()
            if date_key not in session_map:
                session_map[date_key] = []
            session_map[date_key].append(s)

        sessions_ordered = sorted(session_map.items(), key=lambda x: x[0])

        # Build history and compute 1RM per session
        history = []
        session_1rms = []
        for date_key, sets in reversed(sessions_ordered):  # newest first for history
            best_1rm_in_session = None
            total_weight = 0.0
            total_reps = 0
            total_sets = len(sets)
            for s in sets:
                if s.weight_kg and s.reps:
                    est = _epley_1rm(s.weight_kg, s.reps)
                    if best_1rm_in_session is None or est > best_1rm_in_session:
                        best_1rm_in_session = est
                    total_weight += s.weight_kg
                    total_reps += s.reps
            avg_weight = total_weight / len(sets) if sets else None
            history.append({
                "date": date_key,
                "sets": total_sets,
                "avg_weight_kg": round(avg_weight, 1) if avg_weight else None,
                "estimated_1rm_kg": round(best_1rm_in_session, 1) if best_1rm_in_session else None,
            })
            if best_1rm_in_session:
                session_1rms.append(best_1rm_in_session)

        # Overall best 1RM
        estimated_1rm = max(session_1rms) if session_1rms else None

        # Most recent session data
        last_session_sets = list(sessions_ordered[-1][1])
        last_set = last_session_sets[0]
        last_weight = last_set.weight_kg
        last_reps = last_set.reps
        last_sets_count = len(last_session_sets)

        # Progression trend (oldest→newest for slope)
        chronological_1rms = list(reversed(session_1rms))
        progression = _linear_slope(chronological_1rms)

        return ExerciseContext(
            exercise_id=exercise_id,
            exercise_name=exercise.name,
            sessions_analyzed=len(sessions_ordered),
            estimated_1rm_kg=round(estimated_1rm, 1) if estimated_1rm else None,
            last_weight_kg=last_weight,
            last_reps=last_reps,
            last_sets=last_sets_count,
            progression_kg_per_session=round(progression, 2) if progression is not None else None,
            recent_history=history[:8],
        )

    def build_performance_overview(self, days: int = 90) -> PerformanceOverview:
        if self._sessions is None:
            raise RuntimeError("session_repository required for build_performance_overview")

        recent_sessions = self._sessions.list_recent(days)

        # Group all sets by exercise, collecting per-session data
        # Structure: {exercise_id: {date_key: [sets]}}
        exercise_sessions: dict[int, dict[str, list]] = {}
        exercise_names: dict[int, str] = {}

        for session in recent_sessions:
            for s in session.exercise_sets:
                eid = s.exercise_id
                date_key = session.date.isoformat()
                if eid not in exercise_sessions:
                    exercise_sessions[eid] = {}
                    exercise_names[eid] = s.exercise.name
                if date_key not in exercise_sessions[eid]:
                    exercise_sessions[eid][date_key] = []
                exercise_sessions[eid][date_key].append(s)

        exercise_data: list[ExercisePerformanceData] = []

        for eid, sessions_by_date in exercise_sessions.items():
            sessions_ordered = sorted(sessions_by_date.items(), key=lambda x: x[0])

            # Chronological lists
            session_weights: list[float] = []
            session_1rms: list[float] = []
            last_weight: float | None = None

            for _, sets in sessions_ordered:
                best_1rm = None
                total_weight = 0.0
                count = 0
                for s in sets:
                    if s.weight_kg and s.reps:
                        est = _epley_1rm(s.weight_kg, s.reps)
                        if best_1rm is None or est > best_1rm:
                            best_1rm = est
                        total_weight += s.weight_kg
                        count += 1
                if count:
                    session_weights.append(total_weight / count)
                if best_1rm:
                    session_1rms.append(best_1rm)

            if session_weights:
                last_weight = session_weights[-1]

            estimated_1rm = round(max(session_1rms), 1) if session_1rms else None
            slope = _linear_slope(session_1rms)
            status, suggestion = _exercise_status_and_suggestion(session_weights, session_1rms)

            exercise_data.append(ExercisePerformanceData(
                exercise_id=eid,
                exercise_name=exercise_names[eid],
                status=status,
                sessions_count=len(sessions_ordered),
                progression_kg_per_session=round(slope, 2) if slope is not None else None,
                estimated_1rm_kg=estimated_1rm,
                last_weight_kg=round(last_weight, 1) if last_weight else None,
                suggestion=suggestion,
            ))

        # Sort: problems first (declining, stagnating), then progressing
        status_order = {"declining": 0, "stagnating": 1, "maintaining": 2, "progressing": 3, "insufficient_data": 4}
        exercise_data.sort(key=lambda e: status_order.get(e.status, 5))

        return PerformanceOverview(
            period_days=days,
            sessions_analyzed=len(recent_sessions),
            exercises_tracked=len(exercise_data),
            exercise_data=exercise_data,
        )

    def save_quality_score(self, session_id: int, score: int) -> None:
        if self._sessions is None:
            raise RuntimeError("session_repository required for save_quality_score")
        self._sessions.update_quality_score(session_id, score)

    def get_session_context(self, session_id: int) -> SessionContext:
        if self._sessions is None:
            raise RuntimeError("session_repository required for get_session_context")

        session = self._sessions.get_by_id(session_id)
        if session is None:
            raise NotFoundError("WorkoutSession", session_id)

        entries = []
        total_volume = 0.0
        for s in session.exercise_sets:
            sets_count = s.sets or 1
            volume = (s.weight_kg or 0.0) * (s.reps or 0) * sets_count
            total_volume += volume
            entries.append({
                "exercise": s.exercise.name if s.exercise else f"Exercise #{s.exercise_id}",
                "sets": s.sets,
                "reps": s.reps,
                "weight_kg": s.weight_kg,
                "notes": s.notes,
                "volume_kg": round(volume, 1),
            })

        return SessionContext(
            session_id=session_id,
            session_date=session.date.isoformat(),
            duration_minutes=session.duration_minutes,
            notes=session.notes,
            exercise_entries=entries,
            total_volume_kg=round(total_volume, 1),
        )