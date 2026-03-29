from __future__ import annotations

from pathlib import Path
from typing import Any

from .heap_snapshot import summarize_snapshot


def _to_class_map(summary: dict[str, Any]) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for row in summary["class_aggregates"]:
        out[row["class_name"]] = row
    return out


def triage_three_snapshots(
    baseline_path: Path, mid_path: Path, latest_path: Path
) -> dict[str, Any]:
    baseline = summarize_snapshot(baseline_path)
    mid = summarize_snapshot(mid_path)
    latest = summarize_snapshot(latest_path)

    baseline_map = _to_class_map(baseline)
    mid_map = _to_class_map(mid)
    latest_map = _to_class_map(latest)

    candidate_names = sorted(set(baseline_map) | set(mid_map) | set(latest_map))
    candidates = []
    for name in candidate_names:
        b = baseline_map.get(name, {"retained_size": 0, "object_count": 0})
        m = mid_map.get(name, {"retained_size": 0, "object_count": 0})
        l = latest_map.get(name, {"retained_size": 0, "object_count": 0})
        retained_growth_1 = m["retained_size"] - b["retained_size"]
        retained_growth_2 = l["retained_size"] - m["retained_size"]
        total_growth = l["retained_size"] - b["retained_size"]
        monotonic_growth = retained_growth_1 >= 0 and retained_growth_2 >= 0
        object_growth = l["object_count"] - b["object_count"]

        if total_growth <= 0:
            continue

        score = total_growth
        if monotonic_growth:
            score = int(score * 1.2)
        if object_growth > 0:
            score += object_growth * 100

        candidates.append(
            {
                "class_name": name,
                "baseline_retained": b["retained_size"],
                "mid_retained": m["retained_size"],
                "latest_retained": l["retained_size"],
                "total_retained_growth": total_growth,
                "object_growth": object_growth,
                "monotonic_growth": monotonic_growth,
                "suspicion_score": score,
            }
        )

    candidates.sort(key=lambda x: x["suspicion_score"], reverse=True)

    return {
        "kind": "three_snapshot_leak_triage",
        "snapshots": {
            "baseline": baseline.get("snapshot_id"),
            "mid": mid.get("snapshot_id"),
            "latest": latest.get("snapshot_id"),
        },
        "top_suspects": candidates[:10],
    }
