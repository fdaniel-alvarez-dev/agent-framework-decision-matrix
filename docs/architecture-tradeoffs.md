# Architecture Trade-Offs

This project models framework choice as a constraint exercise.

## Why Constraints Instead of Benchmarks

Agent frameworks vary across orchestration style, state handling, ecosystem integration, provider coupling, deployment posture, observability, and human review. A single synthetic benchmark would hide the architectural decisions the matrix is intended to make explicit.

The matrix therefore asks a narrower question:

> Given this scenario's constraints, which frameworks appear eligible and how do their documented capabilities map to the scenario weights?

## Criteria

- `graph_control`: explicit workflow or graph orchestration.
- `durable_state`: persistence, memory, checkpointing, or resumability posture.
- `typed_code`: typed implementation ergonomics and language support.
- `vendor_portability`: ability to avoid a single provider-centered architecture.
- `cloud_native_deployment`: documented production hosting or cloud deployment alignment.
- `observability_hooks`: tracing, debugging, evaluation, or monitoring posture.
- `human_review`: support for approval, review, handoff, or human-in-the-loop workflow design.
- `ecosystem_integration`: fit with the surrounding vendor or open ecosystem.

## Interpretation Rules

Scores are scenario-specific. A high score means the framework record maps well to the selected constraints. An ineligible result means one or more scenario minimums were missed when that scenario treats minimum failures as disqualifying.

The matrix does not measure latency, accuracy, cost, reliability, or developer productivity. Those require a separate experiment with controlled workloads and implementation parity.
