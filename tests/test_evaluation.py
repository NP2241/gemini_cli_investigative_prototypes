import json
from pathlib import Path

from gemini_cli_investigative_prototypes.evaluation import evaluate_reduction


def test_evaluate_reduction_outputs_metrics_and_report(tmp_path: Path) -> None:
    payload = evaluate_reduction(output_dir=tmp_path)
    assert payload["kind"] == "evaluation_metrics_v1"
    assert payload["scenario_count"] >= 3
    assert (tmp_path / "evaluation_metrics.json").exists()
    assert (tmp_path / "evaluation_report.md").exists()
    saved = json.loads((tmp_path / "evaluation_metrics.json").read_text(encoding="utf-8"))
    assert "average_byte_reduction_ratio" in saved
