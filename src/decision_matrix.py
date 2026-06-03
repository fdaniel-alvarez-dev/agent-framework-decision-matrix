"""Command-line interface for the agent framework decision matrix."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.score_frameworks import (
    DecisionMatrixError,
    find_scenario,
    load_json_compatible_yaml,
    score_frameworks,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FRAMEWORKS_PATH = PROJECT_ROOT / "data" / "frameworks.yml"
DEFAULT_CONSTRAINTS_PATH = PROJECT_ROOT / "data" / "constraints.yml"


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser."""
    parser = argparse.ArgumentParser(
        description="Score agent frameworks against explicit production constraints."
    )
    parser.add_argument(
        "--frameworks",
        type=Path,
        default=DEFAULT_FRAMEWORKS_PATH,
        help="Path to JSON-compatible YAML framework data.",
    )
    parser.add_argument(
        "--constraints",
        type=Path,
        default=DEFAULT_CONSTRAINTS_PATH,
        help="Path to JSON-compatible YAML scenario constraints.",
    )
    parser.add_argument(
        "--scenario",
        default="regulated_enterprise",
        help="Scenario id from constraints data.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print stable JSON instead of a text table.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        frameworks = load_json_compatible_yaml(args.frameworks)
        constraints = load_json_compatible_yaml(args.constraints)
        scenario = find_scenario(constraints, args.scenario)
        results = score_frameworks(frameworks, constraints, args.scenario)
    except DecisionMatrixError as exc:
        parser.exit(2, f"error: {exc}\n")

    if args.json:
        payload = {
            "scenario": {
                "id": scenario["id"],
                "title": scenario["title"],
                "disqualify_on_minimum_failure": scenario["disqualify_on_minimum_failure"],
            },
            "results": [result.as_dict() for result in results],
            "claim_boundary": "Scores are scenario-specific and are not benchmark results.",
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0

    print(f"Scenario: {scenario['title']} ({scenario['id']})")
    print("Boundary: scenario-specific scoring, not a benchmark.")
    print()
    print(f"{'Rank':<5} {'Framework':<28} {'Score':<8} {'Eligible':<9} Minimum failures")
    print("-" * 88)
    for rank, result in enumerate(results, start=1):
        failures = ", ".join(result.failed_minimums) if result.failed_minimums else "-"
        print(
            f"{rank:<5} {result.framework_name:<28} "
            f"{result.normalized_score:.3f}   {str(result.eligible):<9} {failures}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
