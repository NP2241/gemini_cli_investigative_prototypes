# Investigation Summary

## Capture metadata

- Mode: `simulated_capture`
- Labels: `baseline, mid, latest`

## Top suspects

| Class | Growth (bytes) | Score | Monotonic |
|---|---:|---:|:---:|
| RequestContext | 33000 | 39800 | True |
| Buffer | 19100 | 23120 | True |
| String | 500 | 600 | True |
| Array | 400 | 480 | True |

## Root-cause suggestions

### RequestContext
- Why flagged: RequestContext ranked high with suspicion score 39800.
- Hypothesis: Objects likely survive across phases due to retained references (cache/listener/session lifecycle mismatch).
- Next steps:
  - Filter heap snapshots by `RequestContext` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### Buffer
- Why flagged: Buffer ranked high with suspicion score 23120.
- Hypothesis: Objects likely survive across phases due to retained references (cache/listener/session lifecycle mismatch).
- Next steps:
  - Filter heap snapshots by `Buffer` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### String
- Why flagged: String ranked high with suspicion score 600.
- Hypothesis: Retained bytes rise steadily; investigate long-lived owners and roots.
- Next steps:
  - Filter heap snapshots by `String` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### Array
- Why flagged: Array ranked high with suspicion score 480.
- Hypothesis: Retained bytes rise steadily; investigate long-lived owners and roots.
- Next steps:
  - Filter heap snapshots by `Array` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.
