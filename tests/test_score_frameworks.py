from pathlib import Path

from src.score_frameworks import load_json_compatible_yaml, score_frameworks

ROOT = Path(__file__).resolve().parents[1]


def test_regulated_enterprise_scores_are_deterministic() -> None:
    frameworks = load_json_compatible_yaml(ROOT / "data" / "frameworks.yml")
    constraints = load_json_compatible_yaml(ROOT / "data" / "constraints.yml")

    first = [
        result.as_dict()
        for result in score_frameworks(frameworks, constraints, "regulated_enterprise")
    ]
    second = [
        result.as_dict()
        for result in score_frameworks(frameworks, constraints, "regulated_enterprise")
    ]

    assert first == second
    assert all("normalized_score" in result for result in first)


def test_minimum_failures_make_graph_scenario_ineligible() -> None:
    frameworks = load_json_compatible_yaml(ROOT / "data" / "frameworks.yml")
    constraints = load_json_compatible_yaml(ROOT / "data" / "constraints.yml")

    results = score_frameworks(frameworks, constraints, "graph_heavy_orchestration")
    by_id = {result.framework_id: result for result in results}

    assert by_id["openai_agents_sdk"].failed_minimums == ("durable_state", "graph_control")
    assert by_id["openai_agents_sdk"].eligible is False
    assert by_id["langgraph"].eligible is True


def test_provider_native_scenario_reports_failures_without_disqualification() -> None:
    frameworks = load_json_compatible_yaml(ROOT / "data" / "frameworks.yml")
    constraints = load_json_compatible_yaml(ROOT / "data" / "constraints.yml")

    results = score_frameworks(frameworks, constraints, "provider_native_speed")

    assert all(result.eligible for result in results)
