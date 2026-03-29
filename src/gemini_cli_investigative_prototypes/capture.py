from __future__ import annotations

import json
from pathlib import Path
import shutil
import time
from typing import Any

from .cdp_heap_capture import CdpSession
from .investigation_bundle import build_investigation_bundle
from .node_inspector import resolve_inspect_ws_url
from .v8_adapter import normalize_v8_heapsnapshot


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _capture_live_via_cdp(
    *,
    inspect_ws_url: str,
    output_dir: Path,
    labels: list[str],
    interval_sec: float,
) -> tuple[list[Path], dict[str, Any]]:
    raw_dir = output_dir / "raw"
    normalized_dir = output_dir / "normalized"
    raw_dir.mkdir(parents=True, exist_ok=True)
    normalized_dir.mkdir(parents=True, exist_ok=True)

    session = CdpSession(inspect_ws_url)
    normalized_paths: list[Path] = []
    started = time.time()
    try:
        for idx, label in enumerate(labels):
            if idx > 0:
                time.sleep(interval_sec)
            raw_snapshot = session.take_heap_snapshot()
            raw_path = raw_dir / f"{idx+1:02d}_{label}.heapsnapshot"
            raw_path.write_text(raw_snapshot, encoding="utf-8")
            normalized = normalize_v8_heapsnapshot(
                json.loads(raw_snapshot),
                snapshot_id=label,
                timestamp_ms=int((time.time() - started) * 1000),
            )
            normalized_path = normalized_dir / f"{idx+1:02d}_{label}.json"
            _write_json(normalized_path, normalized)
            normalized_paths.append(normalized_path)
    finally:
        session.close()
    return normalized_paths, {
        "mode": "live_cdp",
        "inspect_ws_url": inspect_ws_url,
        "interval_sec": interval_sec,
        "raw_dir": str(raw_dir),
        "normalized_dir": str(normalized_dir),
    }


def _capture_simulated(
    *,
    simulate_input_dir: Path,
    output_dir: Path,
    labels: list[str],
) -> tuple[list[Path], dict[str, Any]]:
    raw_dir = output_dir / "raw"
    normalized_dir = output_dir / "normalized"
    raw_dir.mkdir(parents=True, exist_ok=True)
    normalized_dir.mkdir(parents=True, exist_ok=True)
    inputs = sorted(simulate_input_dir.glob("*.json"))
    if len(inputs) < 3:
        raise ValueError("Simulated capture requires at least 3 JSON fixture files.")

    normalized_paths: list[Path] = []
    for idx, label in enumerate(labels):
        src = inputs[idx]
        dst_raw = raw_dir / f"{idx+1:02d}_{label}.json"
        shutil.copy2(src, dst_raw)
        payload = json.loads(src.read_text(encoding="utf-8"))
        if "objects" in payload:
            normalized = payload
        else:
            normalized = normalize_v8_heapsnapshot(
                payload,
                snapshot_id=label,
                timestamp_ms=idx * 15000,
            )
        normalized["snapshot_id"] = label
        normalized.setdefault("timestamp_ms", idx * 15000)
        normalized_path = normalized_dir / f"{idx+1:02d}_{label}.json"
        _write_json(normalized_path, normalized)
        normalized_paths.append(normalized_path)

    return normalized_paths, {
        "mode": "simulated_capture",
        "simulate_input_dir": str(simulate_input_dir),
        "raw_dir": str(raw_dir),
        "normalized_dir": str(normalized_dir),
    }


def capture_three_snapshots_workflow(
    *,
    output_dir: Path,
    labels: list[str],
    interval_sec: float,
    inspect_ws_url: str | None,
    inspect_http_url: str | None,
    inspect_target_hint: str | None,
    simulate_input_dir: Path | None,
) -> dict[str, Any]:
    if inspect_ws_url or inspect_http_url:
        ws_url = inspect_ws_url or resolve_inspect_ws_url(
            inspect_http_url=inspect_http_url or "http://127.0.0.1:9229",
            target_hint=inspect_target_hint,
        )
        normalized_paths, metadata = _capture_live_via_cdp(
            inspect_ws_url=ws_url,
            output_dir=output_dir,
            labels=labels,
            interval_sec=interval_sec,
        )
        metadata["inspect_http_url"] = inspect_http_url
        metadata["inspect_target_hint"] = inspect_target_hint
    elif simulate_input_dir:
        normalized_paths, metadata = _capture_simulated(
            simulate_input_dir=simulate_input_dir,
            output_dir=output_dir,
            labels=labels,
        )
    else:
        raise ValueError("Provide either --inspect-ws-url (live) or --simulate-input-dir (demo).")

    bundle = build_investigation_bundle(
        output_dir=output_dir,
        snapshot_paths=normalized_paths,
        labels=labels,
        capture_metadata=metadata,
    )
    return {"bundle_dir": str(output_dir), "bundle": bundle}
