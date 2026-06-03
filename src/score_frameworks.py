"""Deterministic framework scoring for constraint-oriented trade-off analysis."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_CAPABILITY_SCORE = 5
MIN_CAPABILITY_SCORE = 1


class DecisionMatrixError(ValueError):
    """Raised when matrix input data is invalid."""


@dataclass(frozen=True)
class ScoreResult:
    """A scored framework for one constraint scenario."""

    framework_id: str
    framework_name: str
    normalized_score: float
    weighted_score: int
    maximum_score: int
    failed_minimums: tuple[str, ...]
    eligible: bool
    notes: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        """Return a stable JSON-serializable representation."""
        return {
            "framework_id": self.framework_id,
            "framework_name": self.framework_name,
            "normalized_score": round(self.normalized_score, 4),
            "weighted_score": self.weighted_score,
            "maximum_score": self.maximum_score,
            "failed_minimums": list(self.failed_minimums),
            "eligible": self.eligible,
            "notes": list(self.notes),
        }


def load_json_compatible_yaml(path: Path) -> dict[str, Any]:
    """Load a JSON-compatible YAML document using only the standard library."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise DecisionMatrixError(f"Cannot read {path}: {exc}") from exc

    try:
        document = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise DecisionMatrixError(
            f"{path} must be JSON-compatible YAML; parse failed at line {exc.lineno}."
        ) from exc

    if not isinstance(document, dict):
        raise DecisionMatrixError(f"{path} must contain a top-level object.")
    return document


def validate_frameworks_document(document: dict[str, Any]) -> None:
    """Validate framework scoring input."""
    _require_schema_version(document)
    criteria = _require_string_list(document, "criteria")
    framework_ids: set[str] = set()

    frameworks = document.get("frameworks")
    if not isinstance(frameworks, list) or not frameworks:
        raise DecisionMatrixError("frameworks must be a non-empty list.")

    for framework in frameworks:
        if not isinstance(framework, dict):
            raise DecisionMatrixError("Each framework must be an object.")
        framework_id = _require_string(framework, "id")
        if framework_id in framework_ids:
            raise DecisionMatrixError(f"Duplicate framework id: {framework_id}.")
        framework_ids.add(framework_id)
        _require_string(framework, "name")
        _require_string_list(framework, "source_urls")
        _require_string_list(framework, "notes")
        capabilities = framework.get("capabilities")
        if not isinstance(capabilities, dict):
            raise DecisionMatrixError(f"{framework_id}.capabilities must be an object.")
        missing = sorted(set(criteria) - set(capabilities))
        extra = sorted(set(capabilities) - set(criteria))
        if missing:
            raise DecisionMatrixError(f"{framework_id} missing capabilities: {missing}.")
        if extra:
            raise DecisionMatrixError(f"{framework_id} has unknown capabilities: {extra}.")
        for criterion, value in capabilities.items():
            if not isinstance(value, int) or isinstance(value, bool):
                raise DecisionMatrixError(f"{framework_id}.{criterion} must be an integer.")
            if value < MIN_CAPABILITY_SCORE or value > MAX_CAPABILITY_SCORE:
                raise DecisionMatrixError(
                    f"{framework_id}.{criterion} must be between "
                    f"{MIN_CAPABILITY_SCORE} and {MAX_CAPABILITY_SCORE}."
                )


def validate_constraints_document(document: dict[str, Any], criteria: set[str]) -> None:
    """Validate scenario constraints against known criteria."""
    _require_schema_version(document)
    scenario_ids: set[str] = set()
    scenarios = document.get("scenarios")
    if not isinstance(scenarios, list) or not scenarios:
        raise DecisionMatrixError("scenarios must be a non-empty list.")

    for scenario in scenarios:
        if not isinstance(scenario, dict):
            raise DecisionMatrixError("Each scenario must be an object.")
        scenario_id = _require_string(scenario, "id")
        if scenario_id in scenario_ids:
            raise DecisionMatrixError(f"Duplicate scenario id: {scenario_id}.")
        scenario_ids.add(scenario_id)
        _require_string(scenario, "title")
        if not isinstance(scenario.get("disqualify_on_minimum_failure"), bool):
            raise DecisionMatrixError(
                f"{scenario_id}.disqualify_on_minimum_failure must be a boolean."
            )
        weights = scenario.get("weights")
        if not isinstance(weights, dict):
            raise DecisionMatrixError(f"{scenario_id}.weights must be an object.")
        missing_weights = sorted(criteria - set(weights))
        unknown_weights = sorted(set(weights) - criteria)
        if missing_weights:
            raise DecisionMatrixError(f"{scenario_id} missing weights: {missing_weights}.")
        if unknown_weights:
            raise DecisionMatrixError(f"{scenario_id} has unknown weights: {unknown_weights}.")
        for criterion, value in weights.items():
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise DecisionMatrixError(f"{scenario_id}.weights.{criterion} must be positive.")
        minimums = scenario.get("minimums")
        if not isinstance(minimums, dict):
            raise DecisionMatrixError(f"{scenario_id}.minimums must be an object.")
        unknown_minimums = sorted(set(minimums) - criteria)
        if unknown_minimums:
            raise DecisionMatrixError(
                f"{scenario_id} has unknown minimums: {unknown_minimums}."
            )
        for criterion, value in minimums.items():
            if not isinstance(value, int) or isinstance(value, bool):
                raise DecisionMatrixError(f"{scenario_id}.minimums.{criterion} must be integer.")
            if value < MIN_CAPABILITY_SCORE or value > MAX_CAPABILITY_SCORE:
                raise DecisionMatrixError(
                    f"{scenario_id}.minimums.{criterion} must be between "
                    f"{MIN_CAPABILITY_SCORE} and {MAX_CAPABILITY_SCORE}."
                )


def score_frameworks(
    frameworks_document: dict[str, Any],
    constraints_document: dict[str, Any],
    scenario_id: str,
) -> list[ScoreResult]:
    """Score all frameworks for a scenario and return deterministic ordered results."""
    validate_frameworks_document(frameworks_document)
    criteria = set(frameworks_document["criteria"])
    validate_constraints_document(constraints_document, criteria)

    scenario = find_scenario(constraints_document, scenario_id)
    weights = scenario["weights"]
    minimums = scenario["minimums"]
    maximum_score = sum(MAX_CAPABILITY_SCORE * weight for weight in weights.values())
    disqualify = scenario["disqualify_on_minimum_failure"]

    results: list[ScoreResult] = []
    for framework in frameworks_document["frameworks"]:
        capabilities = framework["capabilities"]
        weighted_score = sum(
            capabilities[criterion] * weight for criterion, weight in weights.items()
        )
        failed_minimums = tuple(
            criterion
            for criterion, minimum in sorted(minimums.items())
            if capabilities[criterion] < minimum
        )
        eligible = not failed_minimums or not disqualify
        results.append(
            ScoreResult(
                framework_id=framework["id"],
                framework_name=framework["name"],
                normalized_score=weighted_score / maximum_score,
                weighted_score=weighted_score,
                maximum_score=maximum_score,
                failed_minimums=failed_minimums,
                eligible=eligible,
                notes=tuple(framework["notes"]),
            )
        )

    return sorted(
        results,
        key=lambda result: (
            not result.eligible,
            -result.normalized_score,
            result.framework_name.casefold(),
        ),
    )


def find_scenario(document: dict[str, Any], scenario_id: str) -> dict[str, Any]:
    """Return a scenario by id."""
    for scenario in document.get("scenarios", []):
        if scenario.get("id") == scenario_id:
            return scenario
    raise DecisionMatrixError(f"Unknown scenario: {scenario_id}.")


def _require_schema_version(document: dict[str, Any]) -> None:
    if document.get("schema_version") != 1:
        raise DecisionMatrixError("schema_version must be 1.")


def _require_string(document: dict[str, Any], key: str) -> str:
    value = document.get(key)
    if not isinstance(value, str) or not value:
        raise DecisionMatrixError(f"{key} must be a non-empty string.")
    return value


def _require_string_list(document: dict[str, Any], key: str) -> list[str]:
    value = document.get(key)
    if not isinstance(value, list) or not value:
        raise DecisionMatrixError(f"{key} must be a non-empty list.")
    if not all(isinstance(item, str) and item for item in value):
        raise DecisionMatrixError(f"{key} must contain only non-empty strings.")
    return value
