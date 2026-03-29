from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .heap_snapshot import format_summary_markdown, summarize_snapshot
from .perfetto_export import export_perfetto_trace
from .triage import triage_three_snapshots


def build_root_cause_suggestions(
    triage_result: dict[str, Any], snapshot_summaries: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    suggestions: list[dict[str, Any]] = []
    for suspect in triage_result.get("top_suspects", [])[:5]:
        growth = int(suspect.get("total_retained_growth", 0))
        monotonic = bool(suspect.get("monotonic_growth", False))
        object_growth = int(suspect.get("object_growth", 0))
        class_name = suspect["class_name"]
        evidence = [
            f"retained growth = {growth} bytes",
            f"object growth = {object_growth}",
            f"monotonic growth = {monotonic}",
        ]
        if monotonic and object_growth > 0:
            hypothesis = (
                "Objects likely survive across phases due to retained references "
                "(cache/listener/session lifecycle mismatch)."
            )
        elif monotonic:
            hypothesis = "Retained bytes rise steadily; investigate long-lived owners and roots."
        else:
            hypothesis = "Growth is non-monotonic; investigate burst allocations and cleanup timing."

        suggestions.append(
            {
                "class_name": class_name,
                "why_flagged": (
                    f"{class_name} ranked high with suspicion score "
                    f"{suspect.get('suspicion_score', 0)}."
                ),
                "evidence": evidence,
                "root_cause_hypothesis": hypothesis,
                "next_debugging_steps": [
                    f"Filter heap snapshots by `{class_name}` and inspect dominators/retainers.",
                    "Add lifecycle logging around creation and disposal points.",
                    "Capture a fourth snapshot after forced GC to validate survivorship.",
                ],
            }
        )
    return suggestions


def build_investigation_bundle(
    *,
    output_dir: Path,
    snapshot_paths: list[Path],
    labels: list[str],
    capture_metadata: dict[str, Any],
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summaries_dir = output_dir / "summaries"
    summaries_dir.mkdir(exist_ok=True)

    snapshot_summaries: list[dict[str, Any]] = []
    memory_series: list[dict[str, Any]] = []
    phases: list[dict[str, Any]] = []
    for idx, path in enumerate(snapshot_paths):
        summary = summarize_snapshot(path)
        snapshot_summaries.append(summary)
        (summaries_dir / f"{labels[idx]}_summary.json").write_text(
            json.dumps(summary, indent=2) + "\n",
            encoding="utf-8",
        )
        (summaries_dir / f"{labels[idx]}_summary.md").write_text(
            format_summary_markdown(summary) + "\n",
            encoding="utf-8",
        )
        ts_ms = int(summary.get("timestamp_ms") or idx * 15000)
        phases.append({"label": labels[idx], "timestamp_ms": ts_ms})
        memory_series.append(
            {
                "timestamp_ms": ts_ms,
                "heap_used_mb": round(float(summary["total_self_size"]) / (1024 * 1024), 4),
                "retained_mb": round(float(summary["total_retained_size"]) / (1024 * 1024), 4),
            }
        )

    # Paper-inspired: snapshot-based memory debugging workflow.
    # Adapted here as a 3-snapshot deterministic pipeline: capture -> triage -> reduce/explain.
    triage_result = triage_three_snapshots(snapshot_paths[0], snapshot_paths[1], snapshot_paths[2])
    suggestions = build_root_cause_suggestions(triage_result, snapshot_summaries)

    normalized_investigation = {
        "pid": 1,
        "tid": 1,
        "memory_series": memory_series,
        "phases": phases,
        "findings": [
            {
                "timestamp_ms": phases[-1]["timestamp_ms"],
                "class_name": row["class_name"],
                "suspicion_score": row["suspicion_score"],
                "total_retained_growth": row["total_retained_growth"],
            }
            for row in triage_result.get("top_suspects", [])
        ],
    }
    normalized_trace_path = output_dir / "normalized_investigation.json"
    normalized_trace_path.write_text(
        json.dumps(normalized_investigation, indent=2) + "\n",
        encoding="utf-8",
    )

    perfetto_path = output_dir / "investigation_trace.perfetto.json"
    export_perfetto_trace(normalized_trace_path, perfetto_path)

    bundle = {
        "kind": "investigation_bundle_v1",
        "capture_metadata": capture_metadata,
        "snapshots": [
            {
                "label": labels[idx],
                "path": str(snapshot_paths[idx]),
                "snapshot_id": snapshot_summaries[idx].get("snapshot_id"),
                "timestamp_ms": snapshot_summaries[idx].get("timestamp_ms"),
            }
            for idx in range(3)
        ],
        "triage": triage_result,
        "root_cause_suggestions": suggestions,
        "recommended_next_steps": [
            "Inspect top suspect retainers in DevTools heap viewer.",
            "Instrument creation/disposal boundaries in the target code path.",
            "Repeat 3-snapshot run on representative workload and compare suspect stability.",
        ],
        "artifacts": {
            "perfetto_trace": str(perfetto_path),
            "normalized_trace_input": str(normalized_trace_path),
        },
    }
    (output_dir / "investigation_bundle.json").write_text(
        json.dumps(bundle, indent=2) + "\n",
        encoding="utf-8",
    )
    (output_dir / "leak_triage.json").write_text(
        json.dumps(triage_result, indent=2) + "\n",
        encoding="utf-8",
    )
    write_investigation_summary_markdown(output_dir / "investigation_summary.md", bundle)
    return bundle


def write_investigation_summary_markdown(path: Path, bundle: dict[str, Any]) -> None:
    lines = [
        "# Investigation Summary",
        "",
        "## Capture metadata",
        "",
        f"- Mode: `{bundle['capture_metadata'].get('mode', 'unknown')}`",
        f"- Labels: `{', '.join(s['label'] for s in bundle['snapshots'])}`",
        "",
        "## Top suspects",
        "",
        "| Class | Growth (bytes) | Score | Monotonic |",
        "|---|---:|---:|:---:|",
    ]
    for row in bundle["triage"].get("top_suspects", [])[:5]:
        lines.append(
            f"| {row['class_name']} | {row['total_retained_growth']} | "
            f"{row['suspicion_score']} | {row['monotonic_growth']} |"
        )
    lines.extend(
        [
            "",
            "## Root-cause suggestions",
            "",
        ]
    )
    for suggestion in bundle.get("root_cause_suggestions", []):
        lines.append(f"### {suggestion['class_name']}")
        lines.append(f"- Why flagged: {suggestion['why_flagged']}")
        lines.append(f"- Hypothesis: {suggestion['root_cause_hypothesis']}")
        lines.append("- Next steps:")
        for step in suggestion["next_debugging_steps"]:
            lines.append(f"  - {step}")
        lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
