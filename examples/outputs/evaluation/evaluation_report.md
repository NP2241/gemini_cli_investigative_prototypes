# Reduction Evaluation Report

## Setup

- Evaluation uses reproducible local scenarios from this repo.
- Public dataset usage: `false` (see notes in metrics JSON).

## Aggregate results

- Average byte reduction ratio: `0.6773`
- Average token-proxy reduction ratio: `0.6775`

## Scenario breakdown

### node_leak_live
- Raw bytes: `8506`
- Reduced bytes: `2204`
- Byte reduction ratio: `0.7409`
- Token reduction ratio: `0.7408`
- Top anomaly class: `system / JSArrayBufferData`
- Expected signal hint: `buffer`
- Expected signal present in reduced output: `True`

### listener_leak_simulated
- Raw bytes: `4411`
- Reduced bytes: `2081`
- Byte reduction ratio: `0.5282`
- Token reduction ratio: `0.5281`
- Top anomaly class: `EventListener`
- Expected signal hint: `eventlistener`
- Expected signal present in reduced output: `True`

### stable_low_signal
- Raw bytes: `1627`
- Reduced bytes: `386`
- Byte reduction ratio: `0.7628`
- Token reduction ratio: `0.7635`
- Top anomaly class: `None`
- Expected signal hint: `None`
- Expected signal present in reduced output: `None`

## Interpretation

- Reduction consistently shrinks artifact context before downstream interpretation.
- Contrastive query highlights anomaly-prominent classes relative to baseline bundle.
- This is prototype-grade evaluation, not a standardized external benchmark.
