"""Scenario registry - each sibling module is a self-contained scenario
(TEMPLATE/LABEL/DESCRIPTION), aggregated here into the lookup structures
live_session.py and routes_api.py actually use. Adding a new scenario means
adding one file here (with TEMPLATE/LABEL/DESCRIPTION) and one line in
_MODULES below - nothing else in this package needs to change. The
correction-mandatory rules, difficulty phrasing, and tool instructions are
NOT part of any scenario file - they're shared across every scenario and
appended by build_system_instruction (tutor_instructions.py) after the
scenario's own TEMPLATE, see that file's CONVERSATIONAL_RULES /
DIFFICULTY_INSTRUCTIONS.
"""

from . import airport, cafe, directions, free_learning, letters_and_numbers, restaurant

_MODULES = {
    "free_learning": free_learning,
    "restaurant": restaurant,
    "cafe": cafe,
    "airport": airport,
    "directions": directions,
    "letters_and_numbers": letters_and_numbers,
}

DEFAULT_SCENARIO = "free_learning"
CUSTOM_TOPIC_ID = "custom_topic"
CUSTOM_TOPIC_MAX_LENGTH = 160

SCENARIO_TEMPLATES = {sid: mod.TEMPLATE for sid, mod in _MODULES.items()}

SCENARIO_OPTIONS = [{"id": sid, "label": mod.LABEL, "description": mod.DESCRIPTION} for sid, mod in _MODULES.items()]


def normalize_custom_topic(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("A custom topic is required.")
    topic = value.strip()
    if not topic:
        raise ValueError("A custom topic is required.")
    if len(topic) > CUSTOM_TOPIC_MAX_LENGTH:
        raise ValueError(f"Custom topics must be {CUSTOM_TOPIC_MAX_LENGTH} characters or fewer.")
    return topic
