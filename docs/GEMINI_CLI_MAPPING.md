# Gemini CLI Mapping (POC to Upstream)

This repository is a standalone proof-of-concept for a GSoC proposal, not an upstream Gemini CLI component.

## Where this maps in Gemini CLI

- Skills integration surface:
  - `packages/core/src/skills/skillManager.ts`
  - `packages/core/src/skills/skillLoader.ts`
  - `packages/core/src/tools/activate-skill.ts`
  - `.gemini/skills/*`
- Existing telemetry and memory/perf instrumentation:
  - `packages/core/src/telemetry/memory-monitor.ts`
  - `packages/core/src/telemetry/startupProfiler.ts`
  - `packages/core/src/telemetry/metrics.ts`
  - `packages/core/src/telemetry/trace.ts`
- Existing docs and operator workflows:
  - `docs/cli/skills.md`
  - `docs/cli/telemetry.md`
  - `docs/local-development.md`

## Proposed upstream integration path

1. Add a new diagnostic skill package with explicit, operator-facing workflow docs.
2. Trigger capture of 3 snapshots from a debug target (or from telemetry artifacts).
3. Normalize captured snapshots into a common schema for analyzer compatibility.
4. Run triage analyzers and produce explainable suspect reporting.
5. Export investigation output as Perfetto-compatible trace JSON for timeline inspection.
6. Persist a single investigation bundle artifact for operator handoff.

## What is implemented here vs future upstream work

Implemented in this repo:
- Normalized heap snapshot summarization.
- Three-snapshot leak triage heuristics.
- Automated `capture-three-snapshots` workflow:
  - live CDP capture via inspector websocket URL, or
  - deterministic simulated capture from fixtures.
- Explainable investigation bundle:
  - capture metadata,
  - per-snapshot summaries,
  - ranked suspects,
  - root-cause hypotheses + next debugging steps,
  - Perfetto-compatible trace with phase and suspect annotations.
- Scoped V8 heapsnapshot adapter (`minimal_v8_subset`) to normalized schema.
- Deterministic local reduction/query layer:
  - reusable query pack over investigation bundles,
  - compact `llm_summary.json` extraction,
  - explicit preserved-vs-dropped signal accounting,
  - optional anomaly-vs-baseline comparison.
- CLI entry points and tests.
- Reproducible reduction evaluation harness with scenario-level metrics.

Future work for Gemini CLI upstream:
- Parse broader V8/Chrome heap snapshot dialects with robust compatibility checks.
- Integrate with existing telemetry streams and tracing span boundaries.
- Hook into skill activation and session workflows.
- Add richer retainer-chain evidence extraction and confidence calibration.
- Add CI/nightly investigation artifact generation.
- Harden classification and confidence scoring.
- Evaluate PerfettoSQL / trace-processor style execution of equivalent query packs.

## Key constraints

- This POC favors clarity and proposal credibility over production fidelity.
- Live capture is real for inspector websocket targets, but still prototype-grade.
- The V8 adapter is intentionally scoped and approximates retained size from self size.
- The exporter is intentionally narrow: it demonstrates a viable path, not full Perfetto trace coverage.
- No claim of direct Gemini CLI runtime integration is made by this prototype.

## Why this is a meaningful differentiator

This prototype goes beyond "snapshot parser + diff" by implementing an investigation companion workflow:

- capture -> normalize -> triage -> explain -> timeline export -> bundle handoff,
- with explicit reasoning and debugging guidance per top suspect,
- and with artifact structure that can map to skill/telemetry operator workflows.

Additionally, the repository now includes a real intentionally leaky Node target plus a reproducible `--inspect` capture workflow, making the operator path (start target -> capture snapshots -> emit investigation bundle) closer to how a Gemini CLI investigative skill would be exercised in practice.

The reduction/query layer matters for Gemini CLI because operator artifacts can quickly outgrow practical context windows; deterministic local reduction provides a credible pre-interpretation stage that preserves high-signal findings while dropping low-value bulk data. The current implementation is Python query-pack based, but intentionally shaped to be forward-compatible with trace-processor / PerfettoSQL-style query execution upstream.

Method/paper-inspired adaptation notes live in `docs/METHOD_NOTES.md`, including explicit non-claims about faithful reproduction.
