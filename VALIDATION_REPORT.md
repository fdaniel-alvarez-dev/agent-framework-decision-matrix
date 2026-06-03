# Validation Report

Generated for the initial repository implementation on 2026-06-03.

## Scope

- Offline deterministic Python project.
- Standard-library runtime only.
- JSON-compatible YAML data files.
- Scenario-specific scoring by constraints.
- No benchmark claim.
- No context-free winner claim.

## Official Sources Verified

- LangGraph reference: https://reference.langchain.com/python/langgraph/overview
- OpenAI Agents SDK guide: https://platform.openai.com/docs/guides/agents-sdk/
- OpenAI Agents JS guide: https://openai.github.io/openai-agents-js/guides/agents/
- Google ADK: https://adk.dev/
- Google ADK docs redirect: https://google.github.io/adk-docs/
- Microsoft Agent Framework: https://learn.microsoft.com/en-us/agent-framework/

## Commands

All commands were run from `agent-framework-decision-matrix/`.

```text
python3 -m pytest -o cache_dir=/tmp/agent-framework-decision-matrix-pytest-cache
6 passed in 0.26s

python3 -m ruff check .
All checks passed!

python3 -m compileall src tests
Completed successfully.

python3 -m src.decision_matrix --scenario regulated_enterprise
Completed successfully.
```

## Demo Output

```text
Scenario: Regulated enterprise assistant with audit and cloud governance needs (regulated_enterprise)
Boundary: scenario-specific scoring, not a benchmark.

Rank  Framework                    Score    Eligible  Minimum failures
----------------------------------------------------------------------------------------
1     Microsoft Agent Framework    0.861   True      -
2     LangGraph                    0.842   True      -
3     Google ADK                   0.836   True      -
4     OpenAI Agents SDK            0.745   False     durable_state
```
