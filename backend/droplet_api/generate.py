"""Generation flow: ask a provider, validate, allow one repair attempt."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from droplet_api.providers import Provider
from droplet_api.validator import SpecError, validate

MAX_ATTEMPTS = 2


@dataclass(frozen=True)
class Generated:
    """A valid spec and the number of attempts it took."""

    spec: dict[str, Any]
    attempts: int


@dataclass(frozen=True)
class GenerationFailure:
    """The errors of the last attempt after all attempts failed."""

    errors: list[SpecError]


def generate_spec(provider: Provider, prompt: str, family: str) -> Generated | GenerationFailure:
    """Generate a spec, retrying once with the validation errors as feedback.

    Args:
        provider: Source of candidate specs.
        prompt: The cleaned user prompt.
        family: Requested widget family.

    Returns:
        A valid spec, or the errors of the final attempt. An invalid spec is never returned
        as a success.
    """
    feedback: list[dict[str, str]] | None = None
    errors: list[SpecError] = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        spec = provider.generate(prompt, family, feedback)
        errors = validate(spec)
        if not errors:
            return Generated(spec=spec, attempts=attempt)
        feedback = [e.as_dict() for e in errors]
    return GenerationFailure(errors=errors)
