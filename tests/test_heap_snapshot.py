from pathlib import Path

from gemini_cli_investigative_prototypes.heap_snapshot import summarize_snapshot


def test_summarize_snapshot_returns_expected_totals() -> None:
    root = Path(__file__).resolve().parents[1]
    snapshot = root / "examples" / "heapsnapshots" / "snapshot_01_baseline.json"
    summary = summarize_snapshot(snapshot)
    assert summary["snapshot_id"] == "baseline"
    assert summary["total_objects"] == 7
    assert summary["total_self_size"] > 0
    assert summary["total_retained_size"] > 0
    assert summary["top_classes_by_retained_size"][0]["class_name"] in {"RequestContext", "Buffer"}
