# Investigation Summary

## Capture metadata

- Mode: `live_cdp`
- Labels: `baseline, mid, latest`

## Top suspects

| Class | Growth (bytes) | Score | Monotonic |
|---|---:|---:|:---:|
| system / JSArrayBufferData | 22609920 | 27407904 | True |
| Buffer | 287040 | 620448 | True |
| ArrayBuffer | 264960 | 593952 | True |
| Object | 154560 | 461472 | True |
| heap number | 44160 | 328992 | True |

## Root-cause suggestions

### system / JSArrayBufferData
- Why flagged: system / JSArrayBufferData ranked high with suspicion score 27407904.
- Hypothesis: Objects likely survive across phases due to retained references (cache/listener/session lifecycle mismatch).
- Next steps:
  - Filter heap snapshots by `system / JSArrayBufferData` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### Buffer
- Why flagged: Buffer ranked high with suspicion score 620448.
- Hypothesis: Objects likely survive across phases due to retained references (cache/listener/session lifecycle mismatch).
- Next steps:
  - Filter heap snapshots by `Buffer` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### ArrayBuffer
- Why flagged: ArrayBuffer ranked high with suspicion score 593952.
- Hypothesis: Objects likely survive across phases due to retained references (cache/listener/session lifecycle mismatch).
- Next steps:
  - Filter heap snapshots by `ArrayBuffer` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### Object
- Why flagged: Object ranked high with suspicion score 461472.
- Hypothesis: Objects likely survive across phases due to retained references (cache/listener/session lifecycle mismatch).
- Next steps:
  - Filter heap snapshots by `Object` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.

### heap number
- Why flagged: heap number ranked high with suspicion score 328992.
- Hypothesis: Objects likely survive across phases due to retained references (cache/listener/session lifecycle mismatch).
- Next steps:
  - Filter heap snapshots by `heap number` and inspect dominators/retainers.
  - Add lifecycle logging around creation and disposal points.
  - Capture a fourth snapshot after forced GC to validate survivorship.
