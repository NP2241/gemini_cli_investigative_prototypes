# Method Notes (Paper-Inspired, Prototype Adaptations)

This repo includes **paper/method-inspired** ideas, but does **not** claim exact reproductions.

## 1) SQL-summary-style local RCA reduction

- Paper-inspired idea: use deterministic local summarization/querying before downstream reasoning.
- Implemented here as: a Python query pack over investigation bundle JSON.
- Adapted scope: deterministic functions and ranking, not a full SQL engine or PerfettoSQL runtime.

## 2) Contrastive anomaly-vs-baseline analysis

- Paper-inspired idea: compare anomalous run against baseline to surface discriminative signals.
- Implemented here as: `anomaly_vs_baseline` reduction query on retained-growth deltas.
- Adapted scope: deterministic delta + signal scoring, no formal statistical significance tests.

## 3) Snapshot-based memory debugging workflow

- Paper-inspired idea: multi-snapshot memory debugging as a practical leak-triage foundation.
- Implemented here as: `capture-three-snapshots` -> triage -> bundle -> reduction.
- Adapted scope: 3 snapshots only; heuristic triage and scoped V8 adapter.

## 4) LLM-aware artifact reduction

- Paper-inspired idea: large telemetry artifacts are poor direct model inputs and should be reduced first.
- Implemented here as: `llm_summary.json`, `reduction_stats.json`, `reduction_report.md`.
- Adapted scope: token-proxy estimation is approximate (`len(text)//4`), not model-token exact.

## Public data note

For this prototype, no practical public benchmark corpus was integrated end-to-end without substantial schema/tooling expansion. Instead, the evaluation harness uses reproducible local scenarios:

- live Node leak bundle,
- controlled simulated listener-leak bundle,
- stable/low-signal control bundle.
