# gemini_cli_investigative_prototypes

Standalone proof-of-concept repository for a Gemini CLI GSoC proposal:

- Heap snapshot summarization
- Three-snapshot leak triage
- Perfetto-compatible trace export (expanded)
- Automated 3-snapshot capture workflow (live CDP or deterministic simulation)
- Explainable investigation bundle with root-cause suggestions
- Deterministic local query/reduction layer for compact high-signal summaries
- Reproducible evaluation harness for reduction effectiveness

## What this repo is

- A small, runnable prototype with real CLI tools, workflow bundling, and tests.
- A credibility artifact for proposal writing.
- A bridge between investigative workflow ideas and concrete implementation.

## What this repo is not

- Not a fork of Gemini CLI.
- Not production-ready memory diagnostics.
- Not a complete parser for all native V8 heap snapshot variants.
- Not direct runtime integration with Gemini CLI internals.

## Why this expanded prototype stack

1. `capture-three-snapshots` demonstrates a realistic operator workflow from capture to ranked suspects.
2. `investigation bundle` demonstrates explainability (why flagged, evidence, hypotheses, next steps).
3. `reduce-investigation` demonstrates deterministic local signal extraction before any LLM-style interpretation.
4. `export-perfetto` demonstrates timeline-compatible output suitable for investigation playback.

Together, they map directly to a stronger proposal statement:

`capture -> normalize -> reduce/query -> summarize -> visualize -> explain`

## Paper/Method Inspiration

Some methods are explicitly **paper-inspired** (not exact reproductions):

- SQL-summary-style local RCA reduction -> deterministic query pack.
- Contrastive anomaly-vs-baseline analysis -> `anomaly_vs_baseline` survivors.
- Snapshot-based memory debugging workflow -> 3-snapshot pipeline foundation.
- LLM-aware artifact reduction -> compact `llm_summary.json` + reduction metrics.

See `docs/METHOD_NOTES.md` for adapted scope and explicit non-claims.

## Quickstart install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## CLI usage

### 1) Heap snapshot summarizer

```bash
gcip summarize-heap \
  --input examples/heapsnapshots/snapshot_01_baseline.json \
  --format markdown \
  --output examples/outputs/heap_summary.md
```

### 2) Three-snapshot leak triage

```bash
gcip triage-leaks \
  --baseline examples/heapsnapshots/snapshot_01_baseline.json \
  --mid examples/heapsnapshots/snapshot_02_mid.json \
  --latest examples/heapsnapshots/snapshot_03_latest.json \
  --output examples/outputs/leak_triage.json
```

### 3) Perfetto-compatible exporter

```bash
gcip export-perfetto \
  --input examples/traces/normalized_investigation.json \
  --output examples/outputs/investigation_trace.perfetto.json
```

### 4) Automated 3-snapshot workflow (simulated capture mode)

This mode is fully demoable and deterministic in this repo.

```bash
gcip capture-three-snapshots \
  --simulate-input-dir examples/heapsnapshots \
  --output-dir examples/outputs/live_capture_bundle
```

### 5) Automated 3-snapshot workflow (live Node inspector mode)

If you already have a Node target exposing an inspector endpoint, use:

```bash
gcip capture-three-snapshots \
  --inspect-http-url http://127.0.0.1:9229 \
  --inspect-target-hint leaky_server \
  --interval-sec 5 \
  --output-dir examples/outputs/live_capture_bundle_live
```

This captures raw `.heapsnapshot` payloads via CDP, converts them with a scoped V8 adapter, triages growth, exports Perfetto JSON, and writes a full bundle.

### 6) Deterministic local reduction/query layer

Run a query-pack over an investigation bundle to produce compact high-signal artifacts:

```bash
gcip reduce-investigation \
  --input-bundle examples/outputs/node_leak_demo_bundle/investigation_bundle.json \
  --baseline-bundle examples/outputs/live_capture_bundle/investigation_bundle.json \
  --output-dir examples/outputs/node_leak_demo_reduction
```

Generate a simple benchmark report (size + token-proxy reduction):

```bash
gcip benchmark-reduction \
  --input-bundle examples/outputs/node_leak_demo_bundle/investigation_bundle.json \
  --baseline-bundle examples/outputs/live_capture_bundle/investigation_bundle.json \
  --output examples/outputs/reduction_benchmark.md
```

### 7) Reproducible reduction evaluation harness

```bash
gcip evaluate-reduction \
  --output-dir examples/outputs/evaluation
```

or:

```bash
bash scripts/run_evaluation.sh
```

This runs multiple reproducible scenarios and emits:

- `evaluation_metrics.json`
- `evaluation_report.md`

## Real Node leak demo (copy-paste workflow)

Requirements:

- Node.js 18+ (tested with local Node inspector behavior)
- Python env set up as above

### Option A: one-command demo runner

```bash
bash scripts/run_node_leak_demo.sh
```

This script starts the leaky Node target with `--inspect`, runs `gcip capture-three-snapshots`, and writes:

- `examples/outputs/node_leak_demo_bundle/`

### Option B: manual step-by-step

Terminal 1:

```bash
node --inspect=9229 examples/node_leaks/leaky_server.js
```

Terminal 2:

```bash
source .venv/bin/activate
gcip capture-three-snapshots \
  --inspect-http-url http://127.0.0.1:9229 \
  --inspect-target-hint leaky_server \
  --interval-sec 5 \
  --output-dir examples/outputs/node_leak_demo_bundle
```

## Run tests

```bash
pytest
```

## Example files

- Input snapshots: `examples/heapsnapshots/`
- Real Node leak target: `examples/node_leaks/`
- Minimal V8 fixture: `examples/v8/`
- Input normalized trace payload: `examples/traces/`
- Generated outputs: `examples/outputs/`

## Investigation bundle contents

`capture-three-snapshots` emits:

- `raw/` and `normalized/` snapshot artifacts
- `summaries/*_summary.json` and `summaries/*_summary.md`
- `leak_triage.json`
- `normalized_investigation.json`
- `investigation_trace.perfetto.json`
- `investigation_bundle.json`
- `investigation_summary.md`

`reduce-investigation` emits:

- `query_results.json`
- `llm_summary.json`
- `reduction_stats.json`
- `reduction_report.md`

`evaluate-reduction` emits:

- `evaluation_metrics.json`
- `evaluation_report.md`

The distinct improvement in this repo is the explainable bundle layer:

- per-suspect "why flagged" reasoning,
- explicit evidence fields,
- structured root-cause hypotheses,
- concrete next debugging steps.

The new differentiator is deterministic reduction:

- a reusable query pack over investigation bundles,
- explicit kept vs filtered-out counts per query,
- compact LLM-facing summary extraction,
- optional anomaly-vs-baseline comparison for higher-signal triage.
- quantitative evaluation metrics over reproducible scenarios.

## Real vs scoped/heuristic boundaries

- Real:
  - CDP live snapshot capture from a Node inspector target
  - end-to-end bundle generation with triage + Perfetto output
  - reproducible local leak demo app for manual validation
- Scoped/heuristic:
  - V8 adapter supports a minimal subset and approximates retained size
  - root-cause suggestions are deterministic heuristics, not full semantic diagnosis
  - reduction query-pack is deterministic and reusable, but not a full SQL engine / PerfettoSQL runtime
  - paper-inspired methods are adapted/simplified and explicitly non-faithful reproductions
  - no direct Gemini CLI runtime integration in this standalone repo

## Mapping back to Gemini CLI

See `docs/GEMINI_CLI_MAPPING.md` for:

- likely integration points in Gemini CLI,
- upstream surfaces this POC corresponds to,
- and future work not implemented here.

## Honest prototype claims

You can honestly claim this repo demonstrates:

- a working CLI for snapshot summarization and 3-point leak triage,
- an automated 3-snapshot investigation workflow with bundle artifacts,
- a reproducible output format suitable for proposal demos,
- and a narrow but real Perfetto-compatible export path with phase/finding annotations.
- and a deterministic local reduction/query layer that shrinks bundle context before interpretation.

You should **not** claim:

- production-quality leak diagnosis,
- full schema compatibility for all Node/V8 heapsnapshot variants,
- or completed Gemini CLI integration.
