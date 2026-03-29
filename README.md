# gemini_cli_investigative_prototypes

Standalone proof-of-concept repository for a second Gemini CLI GSoC proposal:

- Heap snapshot summarization
- Three-snapshot leak triage
- Perfetto-compatible trace export (scoped)

## What this repo is

- A small, runnable prototype with real CLI tools and tests.
- A credibility artifact for proposal writing.
- A bridge between investigative workflow ideas and concrete implementation.

## What this repo is not

- Not a fork of Gemini CLI.
- Not production-ready memory diagnostics.
- Not a complete parser for native V8 heap snapshot formats.
- Not direct runtime integration with Gemini CLI internals.

## Why these two prototype components

1. `summarize-heap` + `triage-leaks` demonstrate practical leak triage from memory snapshots.
2. `export-perfetto` demonstrates a credible format bridge for timeline-based inspection.

Together, they map directly to the proposal statement around investigative skills and terminal-first diagnostics.

## Installation

```bash
python -m venv .venv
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

## Run tests

```bash
pytest
```

## Example files

- Input snapshots: `examples/heapsnapshots/`
- Input normalized trace payload: `examples/traces/`
- Generated outputs: `examples/outputs/`

## Mapping back to Gemini CLI

See `docs/GEMINI_CLI_MAPPING.md` for:

- likely integration points in Gemini CLI,
- upstream surfaces this POC corresponds to,
- and future work not implemented here.

## Honest prototype claims

You can honestly claim this repo demonstrates:

- a working CLI for snapshot summarization and 3-point leak triage,
- a reproducible output format suitable for proposal demos,
- and a narrow but real Perfetto-compatible export path.

You should **not** claim:

- production-quality leak diagnosis,
- full schema compatibility for all Node/V8 heapsnapshot variants,
- or completed Gemini CLI integration.
