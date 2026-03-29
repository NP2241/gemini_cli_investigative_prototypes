from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .capture import capture_three_snapshots_workflow
from .reduction import reduce_investigation_bundle


def _run_scenario(
    *,
    scenario_name: str,
    bundle_path: Path,
    baseline_bundle_path: Path,
    output_dir: Path,
    expected_top_hint: str | None,
) -> dict[str, Any]:
    reduced_dir = output_dir / f"{scenario_name}_reduction"
    # Paper-inspired: evaluate deterministic reduction utility with measurable compression.
    # Adapted simplification: byte/token-proxy and signal-presence metrics per scenario.
    result = reduce_investigation_bundle(
        input_bundle_path=bundle_path,
        baseline_bundle_path=baseline_bundle_path,
        output_dir=reduced_dir,
        top_k=5,
    )
    stats = result["stats"]
    query_results = json.loads((reduced_dir / "query_results.json").read_text(encoding="utf-8"))
    llm_summary = json.loads((reduced_dir / "llm_summary.json").read_text(encoding="utf-8"))

    anomaly_query = next(
        (q for q in query_results["queries"] if q["query_id"] == "anomaly_vs_baseline"),
        {"results": []},
    )
    anomaly_top = anomaly_query["results"][0]["class_name"] if anomaly_query["results"] else None
    reduced_classes = {
        str(item.get("class_name", "")).lower() for item in llm_summary.get("reduced_findings", [])
    }
    expected_present = None
    if expected_top_hint:
        expected_present = any(expected_top_hint.lower() in x for x in reduced_classes)

    return {
        "scenario": scenario_name,
        "bundle_path": str(bundle_path),
        "reduction_dir": str(reduced_dir),
        "raw_bytes": stats["raw_bytes"],
        "reduced_bytes": stats["reduced_bytes"],
        "raw_token_proxy": stats["raw_token_proxy"],
        "reduced_token_proxy": stats["reduced_token_proxy"],
        "byte_reduction_ratio": stats["byte_reduction_ratio"],
        "token_reduction_ratio": stats["token_reduction_ratio"],
        "anomaly_top_class": anomaly_top,
        "expected_signal_hint": expected_top_hint,
        "expected_signal_present_in_reduction": expected_present,
    }


def evaluate_reduction(output_dir: Path) -> dict[str, Any]:
    root = Path(__file__).resolve().parents[2]
    examples = root / "examples"
    output_dir.mkdir(parents=True, exist_ok=True)

    stable_bundle_dir = output_dir / "stable_bundle"
    listener_bundle_dir = output_dir / "listener_bundle"
    baseline_bundle_dir = examples / "outputs" / "live_capture_bundle"
    node_leak_bundle_dir = examples / "outputs" / "node_leak_demo_bundle"

    capture_three_snapshots_workflow(
        output_dir=stable_bundle_dir,
        labels=["baseline", "mid", "latest"],
        interval_sec=0.1,
        inspect_ws_url=None,
        inspect_http_url=None,
        inspect_target_hint=None,
        simulate_input_dir=examples / "heapsnapshots_stable",
    )
    capture_three_snapshots_workflow(
        output_dir=listener_bundle_dir,
        labels=["baseline", "mid", "latest"],
        interval_sec=0.1,
        inspect_ws_url=None,
        inspect_http_url=None,
        inspect_target_hint=None,
        simulate_input_dir=examples / "heapsnapshots_listener_leak",
    )

    # Paper-inspired: controlled contrastive scenarios (anomaly vs baseline vs stable control).
    # Adapted simplification: reproducible local fixtures instead of external corpus.
    scenarios = [
        {
            "name": "node_leak_live",
            "bundle_path": node_leak_bundle_dir / "investigation_bundle.json",
            "expected_hint": "buffer",
        },
        {
            "name": "listener_leak_simulated",
            "bundle_path": listener_bundle_dir / "investigation_bundle.json",
            "expected_hint": "eventlistener",
        },
        {
            "name": "stable_low_signal",
            "bundle_path": stable_bundle_dir / "investigation_bundle.json",
            "expected_hint": None,
        },
    ]

    metrics = []
    for scenario in scenarios:
        metrics.append(
            _run_scenario(
                scenario_name=scenario["name"],
                bundle_path=scenario["bundle_path"],
                baseline_bundle_path=baseline_bundle_dir / "investigation_bundle.json",
                output_dir=output_dir,
                expected_top_hint=scenario["expected_hint"],
            )
        )

    avg_byte_reduction = round(
        sum(float(x["byte_reduction_ratio"]) for x in metrics) / len(metrics),
        4,
    )
    avg_token_reduction = round(
        sum(float(x["token_reduction_ratio"]) for x in metrics) / len(metrics),
        4,
    )

    payload: dict[str, Any] = {
        "kind": "evaluation_metrics_v1",
        "method_notes": [
            "Paper-inspired: SQL-summary-style deterministic local reduction before interpretation.",
            "Paper-inspired: contrastive anomaly-vs-baseline prominence scoring.",
            "Paper-inspired: 3-snapshot memory debugging then high-signal reduction.",
        ],
        "public_dataset_used": False,
        "dataset_notes": (
            "No practical public benchmark corpus found in-scope for this narrow prototype; "
            "used reproducible local scenarios (live node leak, simulated listener leak, stable control)."
        ),
        "scenario_count": len(metrics),
        "average_byte_reduction_ratio": avg_byte_reduction,
        "average_token_reduction_ratio": avg_token_reduction,
        "scenarios": metrics,
    }
    (output_dir / "evaluation_metrics.json").write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Reduction Evaluation Report",
        "",
        "## Setup",
        "",
        "- Evaluation uses reproducible local scenarios from this repo.",
        "- Public dataset usage: `false` (see notes in metrics JSON).",
        "",
        "## Aggregate results",
        "",
        f"- Average byte reduction ratio: `{avg_byte_reduction}`",
        f"- Average token-proxy reduction ratio: `{avg_token_reduction}`",
        "",
        "## Scenario breakdown",
        "",
    ]
    for row in metrics:
        lines.extend(
            [
                f"### {row['scenario']}",
                f"- Raw bytes: `{row['raw_bytes']}`",
                f"- Reduced bytes: `{row['reduced_bytes']}`",
                f"- Byte reduction ratio: `{row['byte_reduction_ratio']}`",
                f"- Token reduction ratio: `{row['token_reduction_ratio']}`",
                f"- Top anomaly class: `{row['anomaly_top_class']}`",
                f"- Expected signal hint: `{row['expected_signal_hint']}`",
                (
                    f"- Expected signal present in reduced output: "
                    f"`{row['expected_signal_present_in_reduction']}`"
                ),
                "",
            ]
        )
    lines.extend(
        [
            "## Interpretation",
            "",
            "- Reduction consistently shrinks artifact context before downstream interpretation.",
            "- Contrastive query highlights anomaly-prominent classes relative to baseline bundle.",
            "- This is prototype-grade evaluation, not a standardized external benchmark.",
            "",
        ]
    )
    (output_dir / "evaluation_report.md").write_text("\n".join(lines), encoding="utf-8")
    return payload
