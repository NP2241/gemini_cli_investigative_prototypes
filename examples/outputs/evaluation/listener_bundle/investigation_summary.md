# Investigation Summary

## Capture metadata

- Mode: `simulated_capture`
- Labels: `baseline, mid, latest`

## Top suspects

| Class | Growth (bytes) | Score | Monotonic |
|---|---:|---:|:---:|
| EventListener | 17900 | 21680 | True |
| Closure | 950 | 1140 | True |
| Array | 200 | 240 | True |

## Root-cause suggestions

### EventListener
- Why flagged: EventListener ranked high with suspicion score 21680.
- Hypothesis: Objects likely survive across phases due to retained references (cache/listener/session lifecycle mismatch).
- Next steps:
  - Filter heap snapshots by `EventListener` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### Closure
- Why flagged: Closure ranked high with suspicion score 1140.
- Hypothesis: Retained bytes rise steadily; investigate long-lived owners and roots.
- Next steps:
  - Filter heap snapshots by `Closure` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### Array
- Why flagged: Array ranked high with suspicion score 240.
- Hypothesis: Retained bytes rise steadily; investigate long-lived owners and roots.
- Next steps:
  - Filter heap snapshots by `Array` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.
