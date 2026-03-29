import json
from pathlib import Path

from gemini_cli_investigative_prototypes.investigation_bundle import (
    build_investigation_bundle,
    build_root_cause_suggestions,
)


def test_root_cause_suggestion_structure() -> None:
    triage_result = {
        "top_suspects": [
            {
                "class_name": "RequestContext",
                "total_retained_growth": 1000,
                "object_growth": 2,
                "monotonic_growth": True,
                "suspicion_score": 1200,
            }
        ]
    }
    suggestions = build_root_cause_suggestions(triage_result, snapshot_summaries=[])
    assert len(suggestions) == 1
    suggestion = suggestions[0]
    assert suggestion["class_name"] == "RequestContext"
    assert "why_flagged" in suggestion
    assert "root_cause_hypothesis" in suggestion
    assert len(suggestion["next_debugging_steps"]) >= 2


def test_investigation_bundle_generation(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    snapshot_paths = [
        root / "examples" / "heapsnapshots" / "snapshot_01_baseline.json",
        root / "examples" / "heapsnapshots" / "snapshot_02_mid.json",
        root / "examples" / "heapsnapshots" / "snapshot_03_latest.json",
    ]
    bundle = build_investigation_bundle(
        output_dir=tmp_path,
        snapshot_paths=snapshot_paths,
        labels=["baseline", "mid", "latest"],
        capture_metadata={"mode": "test"},
    )
    assert bundle["kind"] == "investigation_bundle_v1"
    assert (tmp_path / "investigation_bundle.json").exists()
    assert (tmp_path / "investigation_summary.md").exists()
    perfetto = json.loads((tmp_path / "investigation_trace.perfetto.json").read_text(encoding="utf-8"))
    assert "traceEvents" in perfetto
