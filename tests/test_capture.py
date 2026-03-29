import json
from pathlib import Path

from gemini_cli_investigative_prototypes.capture import capture_three_snapshots_workflow


def test_capture_three_snapshots_simulated_bundle(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    result = capture_three_snapshots_workflow(
        output_dir=tmp_path,
        labels=["baseline", "mid", "latest"],
        interval_sec=0.01,
        inspect_ws_url=None,
        inspect_http_url=None,
        inspect_target_hint=None,
        simulate_input_dir=root / "examples" / "heapsnapshots",
    )
    assert Path(result["bundle_dir"]).exists()
    bundle_path = tmp_path / "investigation_bundle.json"
    assert bundle_path.exists()
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    assert bundle["capture_metadata"]["mode"] == "simulated_capture"
    assert len(bundle["root_cause_suggestions"]) >= 1
