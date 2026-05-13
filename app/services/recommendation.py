import base64

import anthropic

from app.schemas.analysis import (
    ExercisePerformanceOut,
    ExerciseStatus,
    PerformanceReportOut,
    RecommendationOut,
    SessionQualityReportOut,
    SessionRating,
    TrainingGoal,
)
from app.services.analysis import AnalysisService, ExerciseContext, PerformanceOverview, SessionContext

_SYSTEM_PROMPT = """\
You are an expert strength and conditioning coach with deep knowledge of exercise science and training periodization.

Your role is to analyze an athlete's training history and provide a precise, evidence-based session recommendation tailored to their goal.

Training goal guidelines:
- strength: 3-5 sets, 1-5 reps, 85-100% 1RM
- hypertrophy: 3-5 sets, 6-12 reps, 67-85% 1RM
- endurance: 2-4 sets, 15-25 reps, 50-67% 1RM
- power: 3-5 sets, 1-5 reps (explosive), 70-90% 1RM with emphasis on bar speed

Always call the `provide_recommendation` tool with your recommendation. Base weight suggestions on the athlete's estimated 1RM and recent performance. Factor in their progression trend — if they are improving, apply a modest overload (2.5–5 kg); if stalled, keep weight constant or reduce volume. Provide a concise, actionable reasoning string (2-3 sentences).
"""

_TOOL_DEFINITION = {
    "name": "provide_recommendation",
    "description": "Provide a structured training session recommendation.",
    "input_schema": {
        "type": "object",
        "properties": {
            "recommended_sets": {
                "type": "integer",
                "description": "Number of sets to perform.",
            },
            "recommended_reps": {
                "type": "integer",
                "description": "Number of reps per set.",
            },
            "recommended_weight_kg": {
                "type": "number",
                "description": "Working weight in kilograms.",
            },
            "reasoning": {
                "type": "string",
                "description": "Brief explanation of the recommendation (2-3 sentences).",
            },
        },
        "required": ["recommended_sets", "recommended_reps", "recommended_weight_kg", "reasoning"],
    },
}


def _format_context(ctx: ExerciseContext, goal: TrainingGoal) -> str:
    lines = [
        f"Exercise: {ctx.exercise_name} (ID {ctx.exercise_id})",
        f"Training goal: {goal.value}",
        f"Sessions analyzed: {ctx.sessions_analyzed}",
    ]
    if ctx.estimated_1rm_kg:
        lines.append(f"Estimated 1RM: {ctx.estimated_1rm_kg} kg")
    if ctx.last_weight_kg:
        lines.append(f"Last session weight: {ctx.last_weight_kg} kg")
    if ctx.last_reps:
        lines.append(f"Last session reps: {ctx.last_reps}")
    if ctx.last_sets:
        lines.append(f"Last session sets: {ctx.last_sets}")
    if ctx.progression_kg_per_session is not None:
        lines.append(f"Progression trend: {ctx.progression_kg_per_session:+.2f} kg/session (1RM slope)")
    if ctx.recent_history:
        lines.append("\nRecent session history (newest first):")
        for entry in ctx.recent_history:
            lines.append(
                f"  {entry['date']} — {entry['sets']} sets, "
                f"avg {entry['avg_weight_kg']} kg, "
                f"est. 1RM {entry['estimated_1rm_kg']} kg"
            )
    return "\n".join(lines)


class RecommendationService:
    def __init__(self, analysis_service: AnalysisService, api_key: str) -> None:
        self._analysis = analysis_service
        self._client = anthropic.Anthropic(api_key=api_key)

    def recommend(self, exercise_id: int, goal: TrainingGoal) -> RecommendationOut:
        ctx = self._analysis.build_context(exercise_id)
        user_message = _format_context(ctx, goal)

        response = self._client.messages.create(
            model="claude-opus-4-7",
            max_tokens=1024,
            thinking={"type": "adaptive"},
            output_config={"effort": "medium"},
            system=[
                {
                    "type": "text",
                    "text": _SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            tools=[_TOOL_DEFINITION],
            tool_choice={"type": "tool", "name": "provide_recommendation"},
            messages=[{"role": "user", "content": user_message}],
        )

        tool_use_block = next(b for b in response.content if b.type == "tool_use")
        data = tool_use_block.input

        return RecommendationOut(
            exercise_id=ctx.exercise_id,
            exercise_name=ctx.exercise_name,
            goal=goal,
            recommended_sets=data["recommended_sets"],
            recommended_reps=data["recommended_reps"],
            recommended_weight_kg=data["recommended_weight_kg"],
            reasoning=data["reasoning"],
        )

    def build_performance_report(self, days: int = 90) -> PerformanceReportOut:
        overview = self._analysis.build_performance_overview(days)

        # Build the summary message for Claude
        lines = [
            f"Training performance report — last {days} days",
            f"Workout sessions: {overview.sessions_analyzed}",
            f"Exercises tracked: {overview.exercises_tracked}",
            "",
            "Per-exercise breakdown:",
        ]
        for e in overview.exercise_data:
            line = (
                f"  [{e.status.upper()}] {e.exercise_name}: "
                f"{e.sessions_count} sessions"
            )
            if e.estimated_1rm_kg:
                line += f", est. 1RM {e.estimated_1rm_kg} kg"
            if e.progression_kg_per_session is not None:
                line += f", trend {e.progression_kg_per_session:+.2f} kg/session"
            if e.last_weight_kg:
                line += f", last weight {e.last_weight_kg} kg"
            lines.append(line)

        user_message = "\n".join(lines)

        assessment_tool = {
            "name": "provide_performance_assessment",
            "description": "Provide a holistic performance assessment of the athlete's training.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "overall_assessment": {
                        "type": "string",
                        "description": "2-3 sentence overall evaluation of training quality and trajectory.",
                    },
                    "highlights": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "2-3 specific things going well (e.g. consistent progression on X).",
                    },
                    "concerns": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "2-3 specific things that need attention or action.",
                    },
                },
                "required": ["overall_assessment", "highlights", "concerns"],
            },
        }

        performance_system_prompt = """\
You are an expert strength and conditioning coach analyzing an athlete's training history.

Your job is to give an honest, actionable assessment of their training quality based on statistical data. Be direct — call out both wins and problems clearly. Use concise, coach-like language.

Always call the `provide_performance_assessment` tool with your findings.
"""

        response = self._client.messages.create(
            model="claude-opus-4-7",
            max_tokens=1024,
            thinking={"type": "adaptive"},
            output_config={"effort": "medium"},
            system=[
                {
                    "type": "text",
                    "text": performance_system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            tools=[assessment_tool],
            tool_choice={"type": "tool", "name": "provide_performance_assessment"},
            messages=[{"role": "user", "content": user_message}],
        )

        tool_use_block = next(b for b in response.content if b.type == "tool_use")
        data = tool_use_block.input

        exercises_out = [
            ExercisePerformanceOut(
                exercise_id=e.exercise_id,
                exercise_name=e.exercise_name,
                status=ExerciseStatus(e.status),
                sessions_count=e.sessions_count,
                progression_kg_per_session=e.progression_kg_per_session,
                estimated_1rm_kg=e.estimated_1rm_kg,
                last_weight_kg=e.last_weight_kg,
                suggestion=e.suggestion,
            )
            for e in overview.exercise_data
        ]

        return PerformanceReportOut(
            period_days=overview.period_days,
            sessions_analyzed=overview.sessions_analyzed,
            exercises_tracked=overview.exercises_tracked,
            exercises=exercises_out,
            overall_assessment=data["overall_assessment"],
            highlights=data["highlights"],
            concerns=data["concerns"],
        )

    def analyze_session_quality(
        self,
        session_id: int,
        images: list[tuple[str, bytes]],
    ) -> SessionQualityReportOut:
        ctx = self._analysis.get_session_context(session_id)

        session_lines = [f"Workout session — {ctx.session_date}"]
        if ctx.duration_minutes:
            session_lines.append(f"Duration: {ctx.duration_minutes} min")
        if ctx.notes:
            session_lines.append(f"Notes: {ctx.notes}")
        session_lines.append(f"Total volume: {ctx.total_volume_kg} kg")
        session_lines.append("")
        session_lines.append("Sets performed:")
        for e in ctx.exercise_entries:
            line = f"  - {e['exercise']}: {e['sets']}×{e['reps']}"
            if e["weight_kg"]:
                line += f" @ {e['weight_kg']} kg  (volume {e['volume_kg']} kg)"
            if e["notes"]:
                line += f"  — {e['notes']}"
            session_lines.append(line)

        content: list[dict] = [{"type": "text", "text": "\n".join(session_lines)}]

        for media_type, data in images:
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": base64.standard_b64encode(data).decode("utf-8"),
                },
            })

        if images:
            content.append({
                "type": "text",
                "text": (
                    "The images above are from this workout session. "
                    "Use both the structured data and the visual information to assess quality."
                ),
            })

        quality_tool = {
            "name": "provide_session_quality",
            "description": "Provide a structured quality assessment of a workout session.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "quality_score": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 10,
                        "description": (
                            "Overall session quality on a 1-10 scale. "
                            "1-3: poor (major issues), 4-5: fair (below average), "
                            "6-7: good (solid session), 8-9: excellent, 10: outstanding."
                        ),
                    },
                    "overall_rating": {
                        "type": "string",
                        "enum": ["excellent", "good", "fair", "poor"],
                        "description": "Overall session quality rating.",
                    },
                    "positives": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "2-4 specific positive aspects of the session.",
                    },
                    "negatives": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "2-4 specific issues or areas for improvement.",
                    },
                    "key_observations": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "2-4 notable observations from the data or photos (form, technique, effort, etc.).",
                    },
                    "summary": {
                        "type": "string",
                        "description": "2-3 sentence overall narrative of the session quality.",
                    },
                },
                "required": ["quality_score", "overall_rating", "positives", "negatives", "key_observations", "summary"],
            },
        }

        quality_system_prompt = """\
You are an expert strength and conditioning coach analyzing a workout session.

You will receive structured session data (exercises, sets, reps, weights, volume) and optionally photos from the session. Photos may show form, posture, equipment use, range of motion, and effort level.

Evaluate:
- Volume and intensity appropriateness
- Set/rep scheme effectiveness
- Form and technique cues visible in photos
- Session structure and exercise balance
- Any red flags or outstanding performance

Be direct, specific, and constructive. Always call the `provide_session_quality` tool.
"""

        response = self._client.messages.create(
            model="claude-opus-4-7",
            max_tokens=1024,
            thinking={"type": "adaptive"},
            output_config={"effort": "medium"},
            system=[
                {
                    "type": "text",
                    "text": quality_system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            tools=[quality_tool],
            tool_choice={"type": "tool", "name": "provide_session_quality"},
            messages=[{"role": "user", "content": content}],
        )

        tool_use_block = next(b for b in response.content if b.type == "tool_use")
        data = tool_use_block.input

        self._analysis.save_quality_score(session_id, data["quality_score"])

        return SessionQualityReportOut(
            session_id=ctx.session_id,
            session_date=ctx.session_date,
            quality_score=data["quality_score"],
            overall_rating=SessionRating(data["overall_rating"]),
            positives=data["positives"],
            negatives=data["negatives"],
            key_observations=data["key_observations"],
            summary=data["summary"],
        )