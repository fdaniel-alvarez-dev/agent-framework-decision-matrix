from pathlib import Path

import pytest

from src.score_frameworks import (
    DecisionMatrixError,
    load_json_compatible_yaml,
    validate_constraints_document,
    validate_frameworks_document,
)

ROOT = Path(__file__).resolve().parents[1]


def test_data_documents_validate_against_schema() -> None:
    frameworks = load_json_compatible_yaml(ROOT / "data" / "frameworks.yml")
    constraints = load_json_compatible_yaml(ROOT / "data" / "constraints.yml")

    validate_frameworks_document(frameworks)
    validate_constraints_document(constraints, set(frameworks["criteria"]))


def test_constraints_reject_unknown_criterion() -> None:
    frameworks = load_json_compatible_yaml(ROOT / "data" / "frameworks.yml")
    constraints = {
        "schema_version": 1,
        "scenarios": [
            {
                "id": "bad",
                "title": "Bad scenario",
                "disqualify_on_minimum_failure": True,
                "weights": {criterion: 1 for criterion in frameworks["criteria"]} | {"unknown": 1},
                "minimums": {},
            }
        ],
    }

    with pytest.raises(DecisionMatrixError, match="unknown weights"):
        validate_constraints_document(constraints, set(frameworks["criteria"]))
