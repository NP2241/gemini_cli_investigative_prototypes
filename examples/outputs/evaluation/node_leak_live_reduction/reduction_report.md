# Reduction Report

- Source bundle: `/Users/neilpendyala/Downloads/gemini_cli_investigative_prototypes/examples/outputs/node_leak_demo_bundle/investigation_bundle.json`
- Raw size: `8506` bytes (~2126 token-proxy)
- Reduced size: `2204` bytes (~551 token-proxy)
- Byte reduction ratio: `0.7409`
- Token reduction ratio: `0.7408`

## Query Pack Results

### top_growth_suspects
- Description: Top suspects by retained-size growth.
- Kept: 5, filtered out: 5
- Top survivor: `system / JSArrayBufferData`
- Why survived: Ranked within top retained-size growth.
- Surviving signal score: `50294324`

### monotonic_candidates
- Description: Monotonic growth suspects with highest suspicion.
- Kept: 5, filtered out: 5
- Top survivor: `system / JSArrayBufferData`
- Why survived: Monotonic across snapshots with strong suspicion score.
- Surviving signal score: `50294324`

### root_cause_candidates
- Description: Evidence-backed root-cause candidates from suggestions + triage.
- Kept: 5, filtered out: 0
- Top survivor: `system / JSArrayBufferData`
- Why survived: system / JSArrayBufferData ranked high with suspicion score 27407904.
- Surviving signal score: `50294324`

### timeline_focus
- Description: Compact findings for timeline annotations and perf investigation.
- Kept: 5, filtered out: 5
- Top survivor: `suspect:system / JSArrayBufferData`
- Why survived: Top suspicious classes selected for timeline signal.
- Surviving signal score: `50294324`

### anomaly_vs_baseline
- Description: Classes that are more prominent in anomaly run vs baseline run.
- Kept: 5, filtered out: 5
- Top survivor: `system / JSArrayBufferData`
- Why survived: Growth materially higher than baseline run.
- Surviving signal score: `72904244`

## Preserved vs dropped

- Preserved: top growth signals, monotonic suspects, root-cause evidence, timeline-focused findings.
- Dropped: raw heap graph details and lower-ranked classes to reduce context size.
