from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _counter_event(ts_us: int, name: str, value: float, pid: int, tid: int) -> dict[str, Any]:
    return {
        "name": name,
        "cat": "memory",
        "ph": "C",
        "ts": ts_us,
        "pid": pid,
        "tid": tid,
        "args": {"value": value},
    }


def _instant_event(ts_us: int, name: str, args: dict[str, Any], pid: int, tid: int) -> dict[str, Any]:
    return {
        "name": name,
        "cat": "investigation",
        "ph": "i",
        "s": "g",
        "ts": ts_us,
        "pid": pid,
        "tid": tid,
        "args": args,
    }


def _phase_event(ts_us: int, label: str, pid: int, tid: int) -> dict[str, Any]:
    return {
        "name": f"phase:{label}",
        "cat": "capture_phase",
        "ph": "i",
        "s": "g",
        "ts": ts_us,
        "pid": pid,
        "tid": tid,
        "args": {"label": label},
    }


def export_perfetto_trace(input_path: Path, output_path: Path) -> dict[str, Any]:
    with input_path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    pid = int(payload.get("pid", 1))
    tid = int(payload.get("tid", 1))
    events: list[dict[str, Any]] = []

    for point in payload.get("memory_series", []):
        ts_us = int(point["timestamp_ms"]) * 1000
        events.append(_counter_event(ts_us, "heap_used_mb", float(point["heap_used_mb"]), pid, tid))
        if "retained_mb" in point:
            events.append(_counter_event(ts_us, "retained_mb", float(point["retained_mb"]), pid, tid))
        if "rss_mb" in point:
            events.append(_counter_event(ts_us, "rss_mb", float(point["rss_mb"]), pid, tid))

    for phase in payload.get("phases", []):
        ts_us = int(phase.get("timestamp_ms", 0)) * 1000
        events.append(_phase_event(ts_us, str(phase.get("label", "unknown")), pid, tid))

    for finding in payload.get("findings", []):
        ts_us = int(finding.get("timestamp_ms", 0)) * 1000
        name = f"suspect:{finding['class_name']}"
        args = {
            "score": finding.get("suspicion_score", 0),
            "growth_bytes": finding.get("total_retained_growth", 0),
        }
        events.append(_instant_event(ts_us, name, args, pid, tid))

    events.sort(key=lambda x: x["ts"])

    trace = {"traceEvents": events, "displayTimeUnit": "ms"}
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(trace, f, indent=2)
        f.write("\n")
    return trace
