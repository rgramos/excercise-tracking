# Exercise Tracking API

A REST API for logging workout sessions, tracking body measurements, and getting AI-powered training analysis. Built with FastAPI and MySQL, using Claude Opus as the AI backend.

---

## What it does

- **Track workouts** — create sessions, log exercises with sets, reps, and weights.
- **Track body measurements** — weight, body fat, and key circumferences over time.
- **AI recommendations** — given an exercise and a training goal, Claude analyzes your history and recommends the optimal sets, reps, and weight for your next session.
- **Performance report** — a full overview of all your exercises in a period: which ones are progressing, which are stagnating, and a coach-level written assessment.
- **Session quality analysis** — upload photos from a session and get a 1–10 quality score, detailed positives/negatives, and form observations from the images. The score is saved permanently to the session record.

---

## Tech stack

| Layer | Technology |
|---|---|
| API framework | FastAPI |
| Database | MySQL 8+ |
| ORM | SQLAlchemy 2.0 |
| AI | Anthropic Claude Opus 4.7 |
| Runtime | Python 3.11+ |

---

## Prerequisites

- Python 3.11 or higher
- MySQL 8.0 or higher (running and accessible)
- An [Anthropic API key](https://console.anthropic.com/) (for the analysis endpoints)

---

## Setup from scratch

### 1. Clone the repository

```bash
git clone <repository-url>
cd excercise-tracking
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the MySQL database

Connect to your MySQL instance and run:

```sql
CREATE DATABASE exercise_tracking CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Configure environment variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=exercise_tracking
ANTHROPIC_API_KEY=sk-ant-...
```

> The `ANTHROPIC_API_KEY` is only required for the `/analysis/*` endpoints. The rest of the API works without it.

### 6. Run database migrations

```bash
alembic upgrade head
```

This creates all tables in the database. Run this once on first setup and again whenever you pull new changes that include new migrations.

### 7. Start the server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

---

## Interactive documentation

Once the server is running, open your browser:

| URL | Description |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — try every endpoint interactively |
| `http://localhost:8000/redoc` | ReDoc — clean reference documentation |

---

## API overview

### Muscle Groups — `/muscle-groups`

Catalog of muscle groups (Chest, Back, Legs, etc.) that exercises can be linked to.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/muscle-groups/` | List all muscle groups |
| GET | `/muscle-groups/{id}` | Get a single muscle group |
| POST | `/muscle-groups/` | Create a muscle group |
| PATCH | `/muscle-groups/{id}` | Update a muscle group |
| DELETE | `/muscle-groups/{id}` | Delete a muscle group |

---

### Exercises — `/exercises`

The exercise catalog. Each exercise can optionally be linked to a muscle group.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/exercises/` | List all exercises |
| GET | `/exercises/{id}` | Get a single exercise |
| POST | `/exercises/` | Create an exercise |
| PATCH | `/exercises/{id}` | Update an exercise |
| DELETE | `/exercises/{id}` | Delete an exercise |

---

### Workout Sessions — `/workout-sessions`

A session represents one day at the gym. It holds metadata (date, duration, notes) and a quality score once analyzed.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/workout-sessions/` | List all sessions |
| GET | `/workout-sessions/{id}` | Get a session with all its sets |
| POST | `/workout-sessions/` | Create a session |
| PATCH | `/workout-sessions/{id}` | Update a session |
| DELETE | `/workout-sessions/{id}` | Delete a session (cascades to its sets) |

---

### Exercise Sets — `/workout-sessions/{session_id}/sets`

The sets logged within a session: exercise performed, number of sets, reps, and weight.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/workout-sessions/{id}/sets/` | List all sets in a session |
| GET | `/workout-sessions/{id}/sets/{set_id}` | Get a specific set |
| POST | `/workout-sessions/{id}/sets/` | Log a set in a session |
| PATCH | `/workout-sessions/{id}/sets/{set_id}` | Update a set |
| DELETE | `/workout-sessions/{id}/sets/{set_id}` | Remove a set |

---

### Body Measurements — `/body-measurements`

Historical record of body metrics: weight, body fat percentage, and key circumferences.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/body-measurements/` | List all measurements |
| GET | `/body-measurements/{id}` | Get a single record |
| POST | `/body-measurements/` | Log a new measurement |
| PATCH | `/body-measurements/{id}` | Update a record |
| DELETE | `/body-measurements/{id}` | Delete a record |

---

### Analysis — `/analysis` _(requires Anthropic API key)_

#### Exercise recommendation

Given an exercise and a training goal, Claude analyzes your history and returns the recommended sets, reps, and weight for your next session.

```
GET /analysis/exercises/{exercise_id}/recommendation?goal={goal}
```

`goal` options: `strength` · `hypertrophy` · `endurance` · `power`

**Example response:**
```json
{
  "exercise_id": 1,
  "exercise_name": "Bench Press",
  "goal": "hypertrophy",
  "recommended_sets": 4,
  "recommended_reps": 8,
  "recommended_weight_kg": 82.5,
  "reasoning": "Your 1RM is trending upward at +1.2 kg/session. 82.5 kg represents ~80% 1RM — optimal for hypertrophy. Slight overload from your last session of 80 kg."
}
```

---

#### Performance report

Analyzes all your exercises over a time window and produces a full coaching report: which exercises are progressing, stagnating, or declining, plus a written assessment.

```
GET /analysis/performance/report?days=90
```

`days` range: 7 – 365 (default: 90)

**Example response:**
```json
{
  "period_days": 90,
  "sessions_analyzed": 24,
  "exercises_tracked": 6,
  "exercises": [
    {
      "exercise_name": "Squat",
      "status": "stagnating",
      "sessions_count": 8,
      "estimated_1rm_kg": 140.0,
      "last_weight_kg": 110.0,
      "suggestion": "Stuck at ~110.0 kg for 3 sessions. Try a 2.5 kg increase next session."
    }
  ],
  "overall_assessment": "...",
  "highlights": ["Deadlift 1RM improved by 12 kg over the period", "..."],
  "concerns": ["Squat has been flat for 3 consecutive sessions", "..."]
}
```

Exercise statuses:

| Status | Meaning |
|---|---|
| `progressing` | 1RM trending upward (≥ 0.5 kg/session) |
| `maintaining` | Stable — small variation, no clear trend |
| `stagnating` | Same weight for 3+ sessions |
| `declining` | 1RM trending downward |
| `insufficient_data` | Fewer than 2 sessions logged |

---

#### Session quality analysis

Upload photos from a session to get a detailed quality report. Claude analyzes both the workout data and the images (form, posture, technique). The quality score (1–10) is saved permanently to the session record.

```
POST /analysis/sessions/{session_id}/quality
Content-Type: multipart/form-data

photos: [file1.jpg, file2.jpg, ...]   ← optional
```

Photos can be JPEG, PNG, GIF, or WebP. You can send zero photos for a data-only analysis.

**Example response:**
```json
{
  "session_id": 7,
  "session_date": "2026-05-10",
  "quality_score": 7,
  "overall_rating": "good",
  "positives": [
    "Strong squat volume — 4×8 at 90 kg is well within hypertrophy range",
    "Session duration of 75 min is appropriate for the volume logged"
  ],
  "negatives": [
    "Bench press depth appears shallow in photo 2 — bar not reaching chest",
    "No warm-up sets logged before heavy compound lifts"
  ],
  "key_observations": [
    "Neutral spine maintained throughout squat in photo 1",
    "Grip width on bench looks narrow — may limit pec engagement"
  ],
  "summary": "A solid session overall with good volume on lower body work. The main area to address is bench press depth and technique — partial reps will limit long-term progress. Small adjustments to setup could meaningfully improve quality."
}
```

Quality score guide: `1–3` poor · `4–5` fair · `6–7` good · `8–9` excellent · `10` outstanding

---

## Typical workflow

1. Create muscle groups (e.g. Chest, Back, Legs)
2. Create exercises linked to those groups (e.g. Bench Press → Chest)
3. Create a workout session for today
4. Log your sets inside that session
5. Call the **recommendation** endpoint before your next session to get AI-suggested weights
6. After training, call the **session quality** endpoint with photos to get a score
7. Check the **performance report** every few weeks to spot stagnation early