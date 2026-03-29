# Reduction Benchmark

- Source bundle: `examples/outputs/node_leak_demo_bundle/investigation_bundle.json`
- Raw bytes: `8506`
- Reduced bytes: `2138`
- Raw token-proxy: `2126`
- Reduced token-proxy: `534`
- Byte reduction ratio: `0.7486`
- Token reduction ratio: `0.7488`

## Interpretation

- Preserved information: top suspects, growth evidence, compact root-cause candidates.
- Dropped information: raw snapshots, lower-ranked classes, and expanded per-class detail.
- Why this matters: deterministic local reduction shrinks context before LLM-style interpretation.
