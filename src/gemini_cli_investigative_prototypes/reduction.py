from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable


def _token_proxy(text: str) -> int:
    # Lightweight deterministic proxy for proposal benchmarking.
    return max(1, len(text) // 4)


def _load_bundle(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("kind") != "investigation_bundle_v1":
        raise ValueError("Input must be an investigation_bundle_v1 JSON payload.")
    return data


def _query_top_growth_suspects(bundle: dict[str, Any], top_k: int) -> dict[str, Any]:
    suspects = list(bundle.get("triage", {}).get("top_suspects", []))
    suspects.sort(key=lambda x: int(x.get("total_retained_growth", 0)), reverse=True)
    kept = suspects[:top_k]
    return {
        "query_id": "top_growth_suspects",
        "description": "Top suspects by retained-size growth.",
        "kept_count": len(kept),
        "filtered_out_count": max(0, len(suspects) - len(kept)),
        "results": [
            {
                "class_name": row["class_name"],
                "total_retained_growth": row["total_retained_growth"],
                "monotonic_growth": row["monotonic_growth"],
                # Paper-inspired: SQL-summary-style local RCA reduction.
                # Adapted as deterministic per-row scoring (not SQL engine).
                "surviving_signal_score": _surviving_signal_score(row),
                "why_survived": "Ranked within top retained-size growth.",
            }
            for row in kept
        ],
    }


def _query_monotonic_candidates(bundle: dict[str, Any], top_k: int) -> dict[str, Any]:
    suspects = list(bundle.get("triage", {}).get("top_suspects", []))
    monotonic = [row for row in suspects if row.get("monotonic_growth")]
    monotonic.sort(key=lambda x: int(x.get("suspicion_score", 0)), reverse=True)
    kept = monotonic[:top_k]
    return {
        "query_id": "monotonic_candidates",
        "description": "Monotonic growth suspects with highest suspicion.",
        "kept_count": len(kept),
        "filtered_out_count": max(0, len(suspects) - len(kept)),
        "results": [
            {
                "class_name": row["class_name"],
                "suspicion_score": row["suspicion_score"],
                "object_growth": row["object_growth"],
                "surviving_signal_score": _surviving_signal_score(row),
                "why_survived": "Monotonic across snapshots with strong suspicion score.",
            }
            for row in kept
        ],
    }


def _query_root_cause_candidates(bundle: dict[str, Any], top_k: int) -> dict[str, Any]:
    suggestions = list(bundle.get("root_cause_suggestions", []))
    triage_map = {
        row["class_name"]: row for row in bundle.get("triage", {}).get("top_suspects", [])
    }
    scored = []
    for item in suggestions:
        triage_row = triage_map.get(item.get("class_name"), {})
        score = int(triage_row.get("suspicion_score", 0))
        scored.append((score, item, triage_row))
    scored.sort(key=lambda x: x[0], reverse=True)
    kept = scored[:top_k]
    return {
        "query_id": "root_cause_candidates",
        "description": "Evidence-backed root-cause candidates from suggestions + triage.",
        "kept_count": len(kept),
        "filtered_out_count": max(0, len(scored) - len(kept)),
        "results": [
            {
                "class_name": suggestion["class_name"],
                "why_survived": suggestion["why_flagged"],
                "evidence": suggestion.get("evidence", [])[:2],
                "root_cause_hypothesis": suggestion.get("root_cause_hypothesis", ""),
                "next_debugging_steps": suggestion.get("next_debugging_steps", [])[:2],
                "suspicion_score": triage_row.get("suspicion_score", 0),
                "surviving_signal_score": _surviving_signal_score(triage_row),
            }
            for _, suggestion, triage_row in kept
        ],
    }


def _query_timeline_focus(bundle: dict[str, Any], top_k: int) -> dict[str, Any]:
    suspects = list(bundle.get("triage", {}).get("top_suspects", []))
    suspects.sort(key=lambda x: int(x.get("suspicion_score", 0)), reverse=True)
    kept = suspects[:top_k]
    snapshot_ts = [s.get("timestamp_ms") for s in bundle.get("snapshots", [])]
    return {
        "query_id": "timeline_focus",
        "description": "Compact findings for timeline annotations and perf investigation.",
        "kept_count": len(kept),
        "filtered_out_count": max(0, len(suspects) - len(kept)),
        "results": [
            {
                "event_name": f"suspect:{row['class_name']}",
                "timestamp_ms": snapshot_ts[-1] if snapshot_ts else None,
                "growth_bytes": row["total_retained_growth"],
                "suspicion_score": row["suspicion_score"],
                "surviving_signal_score": _surviving_signal_score(row),
                "why_survived": "Top suspicious classes selected for timeline signal.",
            }
            for row in kept
        ],
    }


QUERY_PACK: list[tuple[str, Callable[[dict[str, Any], int], dict[str, Any]]]] = [
    ("top_growth_suspects", _query_top_growth_suspects),
    ("monotonic_candidates", _query_monotonic_candidates),
    ("root_cause_candidates", _query_root_cause_candidates),
    ("timeline_focus", _query_timeline_focus),
]


def _surviving_signal_score(row: dict[str, Any], anomaly_delta: int = 0) -> int:
    # Paper-inspired: contrastive anomaly ranking + evidence-weighted survival.
    # Adapted simplification: weighted deterministic score; not a learned model.
    growth = int(row.get("total_retained_growth", row.get("growth_bytes", 0)) or 0)
    suspicion = int(row.get("suspicion_score", 0) or 0)
    object_growth = int(row.get("object_growth", 0) or 0)
    monotonic_bonus = 500 if row.get("monotonic_growth") else 0
    return growth + suspicion + (object_growth * 100) + monotonic_bonus + int(anomaly_delta)


def _build_anomaly_comparison(
    current_bundle: dict[str, Any], baseline_bundle: dict[str, Any], top_k: int
) -> dict[str, Any]:
    current = {x["class_name"]: x for x in current_bundle.get("triage", {}).get("top_suspects", [])}
    baseline = {x["class_name"]: x for x in baseline_bundle.get("triage", {}).get("top_suspects", [])}
    rows = []
    for name, cur in current.items():
        base_growth = int(baseline.get(name, {}).get("total_retained_growth", 0))
        cur_growth = int(cur.get("total_retained_growth", 0))
        delta = cur_growth - base_growth
        if delta <= 0:
            continue
        rows.append(
            {
                "class_name": name,
                "anomaly_delta_growth": delta,
                "current_growth": cur_growth,
                "baseline_growth": base_growth,
                "surviving_signal_score": _surviving_signal_score(cur, anomaly_delta=delta),
                "why_survived": "Growth materially higher than baseline run.",
            }
        )
    # Paper-inspired: contrastive anomaly-vs-baseline analysis.
    # Adapted simplification: delta growth + signal score, no statistical test.
    rows.sort(
        key=lambda x: (x["anomaly_delta_growth"], x["surviving_signal_score"]),
        reverse=True,
    )
    kept = rows[:top_k]
    return {
        "query_id": "anomaly_vs_baseline",
        "description": "Classes that are more prominent in anomaly run vs baseline run.",
        "kept_count": len(kept),
        "filtered_out_count": max(0, len(rows) - len(kept)),
        "results": kept,
    }


def reduce_investigation_bundle(
    *,
    input_bundle_path: Path,
    output_dir: Path,
    top_k: int = 5,
    baseline_bundle_path: Path | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    bundle = _load_bundle(input_bundle_path)
    baseline_bundle = _load_bundle(baseline_bundle_path) if baseline_bundle_path else None

    query_results = []
    for query_id, fn in QUERY_PACK:
        result = fn(bundle, top_k)
        assert result["query_id"] == query_id
        query_results.append(result)
    if baseline_bundle is not None:
        query_results.append(_build_anomaly_comparison(bundle, baseline_bundle, top_k))

    llm_summary_rows: list[dict[str, Any]] = []
    for query in query_results:
        for row in query["results"][:top_k]:
            llm_summary_rows.append(
                {
                    "query_id": query["query_id"],
                    "class_name": row.get("class_name") or row.get("event_name"),
                    "why_survived": row.get("why_survived", ""),
                    "surviving_signal_score": row.get("surviving_signal_score", 0),
                    "evidence": {
                        "growth_bytes": row.get("total_retained_growth", row.get("growth_bytes")),
                        "suspicion_score": row.get("suspicion_score"),
                    },
                    "hypothesis": row.get("root_cause_hypothesis"),
                    "next_steps": row.get("next_debugging_steps", [])[:2],
                }
            )

    # Keep compact, deduplicated high-signal rows for LLM-facing context.
    dedup: dict[str, dict[str, Any]] = {}
    for row in sorted(
        llm_summary_rows,
        key=lambda x: int(x.get("surviving_signal_score", 0)),
        reverse=True,
    ):
        key = str(row.get("class_name"))
        if key and key not in dedup:
            dedup[key] = row

    query_payload = {
        "kind": "investigation_query_results_v1",
        "source_bundle": str(input_bundle_path),
        "query_count": len(query_results),
        "queries": query_results,
    }
    llm_payload = {
        "kind": "llm_facing_summary_v1",
        # Paper-inspired: LLM-aware artifact reduction before interpretation.
        # Adapted simplification: deterministic compact JSON, not model compression.
        "intent": "compact high-signal findings for downstream reasoning",
        "source_bundle": str(input_bundle_path),
        "reduced_findings": list(dedup.values())[: top_k],
        "dropped_information": [
            "Full per-class aggregates",
            "Raw snapshots and heap graph detail",
            "Lower-ranked suspects beyond reduction threshold",
        ],
    }

    query_path = output_dir / "query_results.json"
    llm_path = output_dir / "llm_summary.json"
    query_path.write_text(json.dumps(query_payload, indent=2) + "\n", encoding="utf-8")
    llm_path.write_text(json.dumps(llm_payload, indent=2) + "\n", encoding="utf-8")

    raw_text = input_bundle_path.read_text(encoding="utf-8")
    # Track compact summary size as primary reduction target.
    reduced_text = llm_path.read_text(encoding="utf-8")
    stats = {
        "kind": "reduction_stats_v1",
        "input_bundle_path": str(input_bundle_path),
        "raw_bytes": len(raw_text.encode("utf-8")),
        "reduced_bytes": len(reduced_text.encode("utf-8")),
        "raw_token_proxy": _token_proxy(raw_text),
        "reduced_token_proxy": _token_proxy(reduced_text),
    }
    stats["byte_reduction_ratio"] = round(
        1 - (stats["reduced_bytes"] / stats["raw_bytes"]),
        4,
    )
    stats["token_reduction_ratio"] = round(
        1 - (stats["reduced_token_proxy"] / stats["raw_token_proxy"]),
        4,
    )
    stats_path = output_dir / "reduction_stats.json"
    stats_path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")

    report_lines = [
        "# Reduction Report",
        "",
        f"- Source bundle: `{input_bundle_path}`",
        f"- Raw size: `{stats['raw_bytes']}` bytes (~{stats['raw_token_proxy']} token-proxy)",
        f"- Reduced size: `{stats['reduced_bytes']}` bytes (~{stats['reduced_token_proxy']} token-proxy)",
        f"- Byte reduction ratio: `{stats['byte_reduction_ratio']}`",
        f"- Token reduction ratio: `{stats['token_reduction_ratio']}`",
        "",
        "## Query Pack Results",
        "",
    ]
    for query in query_results:
        report_lines.append(f"### {query['query_id']}")
        report_lines.append(f"- Description: {query['description']}")
        report_lines.append(f"- Kept: {query['kept_count']}, filtered out: {query['filtered_out_count']}")
        if query["results"]:
            top = query["results"][0]
            report_lines.append(f"- Top survivor: `{top.get('class_name', top.get('event_name', 'n/a'))}`")
            report_lines.append(f"- Why survived: {top.get('why_survived', 'n/a')}")
            report_lines.append(f"- Surviving signal score: `{top.get('surviving_signal_score', 0)}`")
        report_lines.append("")
    report_lines.extend(
        [
            "## Preserved vs dropped",
            "",
            "- Preserved: top growth signals, monotonic suspects, root-cause evidence, timeline-focused findings.",
            "- Dropped: raw heap graph details and lower-ranked classes to reduce context size.",
            "",
        ]
    )
    report_path = output_dir / "reduction_report.md"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")

    return {
        "query_results_path": str(query_path),
        "llm_summary_path": str(llm_path),
        "reduction_report_path": str(report_path),
        "reduction_stats_path": str(stats_path),
        "stats": stats,
    }


def benchmark_reduction(
    *,
    input_bundle_path: Path,
    output_path: Path,
    top_k: int = 5,
    baseline_bundle_path: Path | None = None,
) -> dict[str, Any]:
    results = reduce_investigation_bundle(
        input_bundle_path=input_bundle_path,
        output_dir=output_path.parent / (output_path.stem + "_artifacts"),
        top_k=top_k,
        baseline_bundle_path=baseline_bundle_path,
    )
    stats = results["stats"]
    lines = [
        "# Reduction Benchmark",
        "",
        f"- Source bundle: `{input_bundle_path}`",
        f"- Raw bytes: `{stats['raw_bytes']}`",
        f"- Reduced bytes: `{stats['reduced_bytes']}`",
        f"- Raw token-proxy: `{stats['raw_token_proxy']}`",
        f"- Reduced token-proxy: `{stats['reduced_token_proxy']}`",
        f"- Byte reduction ratio: `{stats['byte_reduction_ratio']}`",
        f"- Token reduction ratio: `{stats['token_reduction_ratio']}`",
        "",
        "## Interpretation",
        "",
        "- Preserved information: top suspects, growth evidence, compact root-cause candidates.",
        "- Dropped information: raw snapshots, lower-ranked classes, and expanded per-class detail.",
        "- Why this matters: deterministic local reduction shrinks context before LLM-style interpretation.",
        "",
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return {
        "benchmark_path": str(output_path),
        "artifact_dir": str(output_path.parent / (output_path.stem + "_artifacts")),
        "stats": stats,
    }
