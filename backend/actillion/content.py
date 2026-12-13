"""Content helpers used by the daily loop. The full generator lives in generate.py (phase 4)."""


def emergency_math_prompts(day):
    from .generate import emergency_math_prompts as build

    return build(day)
