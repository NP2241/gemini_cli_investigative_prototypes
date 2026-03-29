# Reduction Report

- Source bundle: `examples/outputs/evaluation/listener_bundle/investigation_bundle.json`
- Raw size: `4411` bytes (~1102 token-proxy)
- Reduced size: `2081` bytes (~520 token-proxy)
- Byte reduction ratio: `0.5282`
- Token reduction ratio: `0.5281`

## Query Pack Results

### top_growth_suspects
- Description: Top suspects by retained-size growth.
- Kept: 3, filtered out: 0
- Top survivor: `EventListener`
- Why survived: Ranked within top retained-size growth.
- Surviving signal score: `40280`

### monotonic_candidates
- Description: Monotonic growth suspects with highest suspicion.
- Kept: 3, filtered out: 0
- Top survivor: `EventListener`
- Why survived: Monotonic across snapshots with strong suspicion score.
- Surviving signal score: `40280`

### root_cause_candidates
- Description: Evidence-backed root-cause candidates from suggestions + triage.
- Kept: 3, filtered out: 0
- Top survivor: `EventListener`
- Why survived: EventListener ranked high with suspicion score 21680.
- Surviving signal score: `40280`

### timeline_focus
- Description: Compact findings for timeline annotations and perf investigation.
- Kept: 3, filtered out: 0
- Top survivor: `suspect:EventListener`
- Why survived: Top suspicious classes selected for timeline signal.
- Surviving signal score: `40280`

### anomaly_vs_baseline
- Description: Classes that are more prominent in anomaly run vs baseline run.
- Kept: 2, filtered out: 0
- Top survivor: `EventListener`
- Why survived: Growth materially higher than baseline run.
- Surviving signal score: `58180`

## Preserved vs dropped

- Preserved: top growth signals, monotonic suspects, root-cause evidence, timeline-focused findings.
- Dropped: raw heap graph details and lower-ranked classes to reduce context size.
