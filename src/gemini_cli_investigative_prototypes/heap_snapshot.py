from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ClassAggregate:
    class_name: str
    object_count: int
    self_size: int
    retained_size: int


def _load_snapshot(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if "objects" not in data or not isinstance(data["objects"], list):
        raise ValueError("Snapshot must contain an 'objects' list.")
    return data


def summarize_snapshot(path: Path) -> dict[str, Any]:
    data = _load_snapshot(path)
    by_class: dict[str, dict[str, int]] = defaultdict(
        lambda: {"object_count": 0, "self_size": 0, "retained_size": 0}
    )
    total_self = 0
    total_retained = 0

    for obj in data["objects"]:
        class_name = str(obj.get("class_name", "Unknown"))
        self_size = int(obj.get("self_size", 0))
        retained_size = int(obj.get("retained_size", self_size))
        by_class[class_name]["object_count"] += 1
        by_class[class_name]["self_size"] += self_size
        by_class[class_name]["retained_size"] += retained_size
        total_self += self_size
        total_retained += retained_size

    aggregates = [
        ClassAggregate(
            class_name=class_name,
            object_count=stats["object_count"],
            self_size=stats["self_size"],
            retained_size=stats["retained_size"],
        )
        for class_name, stats in by_class.items()
    ]
    aggregates.sort(key=lambda x: x.retained_size, reverse=True)

    all_classes = [
        {
            "class_name": a.class_name,
            "object_count": a.object_count,
            "self_size": a.self_size,
            "retained_size": a.retained_size,
        }
        for a in aggregates
    ]
    top = [
        {
            "class_name": a.class_name,
            "object_count": a.object_count,
            "self_size": a.self_size,
            "retained_size": a.retained_size,
        }
        for a in aggregates[:10]
    ]

    return {
        "snapshot_id": data.get("snapshot_id"),
        "timestamp_ms": data.get("timestamp_ms"),
        "total_objects": len(data["objects"]),
        "total_self_size": total_self,
        "total_retained_size": total_retained,
        "class_aggregates": all_classes,
        "top_classes_by_retained_size": top,
    }


def format_summary_markdown(summary: dict[str, Any]) -> str:
    lines = []
    lines.append("# Heap Snapshot Summary")
    lines.append("")
    lines.append(f"- Snapshot: `{summary.get('snapshot_id', 'unknown')}`")
    lines.append(f"- Total objects: `{summary['total_objects']}`")
    lines.append(f"- Total self size: `{summary['total_self_size']}` bytes")
    lines.append(f"- Total retained size: `{summary['total_retained_size']}` bytes")
    lines.append("")
    lines.append("## Top classes by retained size")
    lines.append("")
    lines.append("| Class | Objects | Self Size | Retained Size |")
    lines.append("|---|---:|---:|---:|")
    for row in summary["top_classes_by_retained_size"]:
        lines.append(
            f"| {row['class_name']} | {row['object_count']} | {row['self_size']} | {row['retained_size']} |"
        )
    lines.append("")
    return "\n".join(lines)
