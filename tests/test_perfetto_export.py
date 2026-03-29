import json
from pathlib import Path

from gemini_cli_investigative_prototypes.perfetto_export import export_perfetto_trace


def test_perfetto_export_creates_trace_events(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    input_path = root / "examples" / "traces" / "normalized_investigation.json"
    output_path = tmp_path / "trace.json"
    trace = export_perfetto_trace(input_path, output_path)
    assert output_path.exists()
    assert "traceEvents" in trace
    assert len(trace["traceEvents"]) >= 3

    loaded = json.loads(output_path.read_text(encoding="utf-8"))
    assert loaded["displayTimeUnit"] == "ms"
