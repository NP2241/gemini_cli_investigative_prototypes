# Reduction Report

- Source bundle: `examples/outputs/evaluation/stable_bundle/investigation_bundle.json`
- Raw size: `1627` bytes (~406 token-proxy)
- Reduced size: `386` bytes (~96 token-proxy)
- Byte reduction ratio: `0.7628`
- Token reduction ratio: `0.7635`

## Query Pack Results

### top_growth_suspects
- Description: Top suspects by retained-size growth.
- Kept: 0, filtered out: 0

### monotonic_candidates
- Description: Monotonic growth suspects with highest suspicion.
- Kept: 0, filtered out: 0

### root_cause_candidates
- Description: Evidence-backed root-cause candidates from suggestions + triage.
- Kept: 0, filtered out: 0

### timeline_focus
- Description: Compact findings for timeline annotations and perf investigation.
- Kept: 0, filtered out: 0

### anomaly_vs_baseline
- Description: Classes that are more prominent in anomaly run vs baseline run.
- Kept: 0, filtered out: 0

## Preserved vs dropped

- Preserved: top growth signals, monotonic suspects, root-cause evidence, timeline-focused findings.
- Dropped: raw heap graph details and lower-ranked classes to reduce context size.
