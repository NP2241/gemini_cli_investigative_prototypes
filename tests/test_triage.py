from pathlib import Path

from gemini_cli_investigative_prototypes.triage import triage_three_snapshots


def test_three_snapshot_triage_flags_growth() -> None:
    root = Path(__file__).resolve().parents[1]
    baseline = root / "examples" / "heapsnapshots" / "snapshot_01_baseline.json"
    mid = root / "examples" / "heapsnapshots" / "snapshot_02_mid.json"
    latest = root / "examples" / "heapsnapshots" / "snapshot_03_latest.json"

    result = triage_three_snapshots(baseline, mid, latest)
    assert result["kind"] == "three_snapshot_leak_triage"
    assert len(result["top_suspects"]) >= 1
    assert result["top_suspects"][0]["total_retained_growth"] > 0
