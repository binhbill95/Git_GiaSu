"""Validation and recommendation helpers for the optional learner check."""

DIFFICULTY_BY_COMFORT = {
    "new": "beginner",
    "basic": "beginner",
    "everyday": "intermediate",
    "confident": "advanced",
}

ASSESSMENT_CHOICES = {
    "current_comfort": set(DIFFICULTY_BY_COMFORT),
    "learning_goal": {"travel", "work", "study", "daily_life"},
    "focus_skill": {"speaking", "listening", "reading", "writing"},
    "daily_minutes": {"under_10", "10_20", "20_30", "over_30"},
}


def normalize_learner_assessment(value: object) -> dict:
    """Return only supported survey fields and a coarse starting suggestion."""
    if not isinstance(value, dict):
        raise ValueError("learner_assessment must be an object.")

    normalized = {}
    for field in ("current_comfort", "learning_goal", "focus_skill"):
        answer = value.get(field)
        if not isinstance(answer, str) or answer not in ASSESSMENT_CHOICES[field]:
            raise ValueError(f"learner_assessment.{field} is invalid.")
        normalized[field] = answer

    daily_minutes = value.get("daily_minutes")
    if daily_minutes:
        if not isinstance(daily_minutes, str) or daily_minutes not in ASSESSMENT_CHOICES["daily_minutes"]:
            raise ValueError("learner_assessment.daily_minutes is invalid.")
        normalized["daily_minutes"] = daily_minutes

    normalized["survey_version"] = 1
    normalized["recommended_difficulty"] = DIFFICULTY_BY_COMFORT[normalized["current_comfort"]]
    return normalized
