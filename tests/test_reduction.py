import json
from pathlib import Path

from gemini_cli_investigative_prototypes.reduction import (
    benchmark_reduction,
    reduce_investigation_bundle,
)


def test_reduce_investigation_generates_compact_outputs(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    input_bundle = root / "examples" / "outputs" / "live_capture_bundle" / "investigation_bundle.json"
    result = reduce_investigation_bundle(
        input_bundle_path=input_bundle,
        output_dir=tmp_path,
        top_k=3,
    )
    assert Path(result["query_results_path"]).exists()
    assert Path(result["llm_summary_path"]).exists()
    assert Path(result["reduction_report_path"]).exists()
    stats = json.loads(Path(result["reduction_stats_path"]).read_text(encoding="utf-8"))
    assert stats["raw_bytes"] > stats["reduced_bytes"]
    assert stats["raw_token_proxy"] > stats["reduced_token_proxy"]


def test_reduce_investigation_supports_baseline_vs_anomaly(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    anomaly = root / "examples" / "outputs" / "node_leak_demo_bundle" / "investigation_bundle.json"
    baseline = root / "examples" / "outputs" / "live_capture_bundle" / "investigation_bundle.json"
    result = reduce_investigation_bundle(
        input_bundle_path=anomaly,
        output_dir=tmp_path,
        baseline_bundle_path=baseline,
        top_k=3,
    )
    queries = json.loads(Path(result["query_results_path"]).read_text(encoding="utf-8"))["queries"]
    query_ids = {q["query_id"] for q in queries}
    assert "anomaly_vs_baseline" in query_ids


def test_benchmark_reduction_writes_report(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    input_bundle = root / "examples" / "outputs" / "node_leak_demo_bundle" / "investigation_bundle.json"
    output_path = tmp_path / "reduction_benchmark.md"
    result = benchmark_reduction(
        input_bundle_path=input_bundle,
        output_path=output_path,
        top_k=3,
    )
    assert Path(result["benchmark_path"]).exists()
    assert result["stats"]["raw_bytes"] > 0
