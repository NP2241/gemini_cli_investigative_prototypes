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
2. Feed existing telemetry/memory snapshots into normalized intermediate JSON.
3. Run triage analyzers against 3 snapshots (baseline/mid/latest) in a reproducible workflow.
4. Export investigation output as Perfetto-compatible trace JSON for timeline inspection.

## What is implemented here vs future upstream work

Implemented in this repo:
- Normalized heap snapshot summarization.
- Three-snapshot leak triage heuristics.
- Narrow Perfetto-compatible JSON export.
- CLI entry points and tests.

Future work for Gemini CLI upstream:
- Parse real V8/Chrome heap snapshot schemas directly.
- Integrate with existing telemetry streams and tracing span boundaries.
- Hook into skill activation and session workflows.
- Add CI/nightly investigation artifact generation.
- Harden classification and confidence scoring.

## Key constraints

- This POC favors clarity and proposal credibility over production fidelity.
- The exporter is intentionally narrow: it demonstrates a viable path, not full Perfetto trace coverage.
- No claim of direct Gemini CLI runtime integration is made by this prototype.
