import json
from pathlib import Path

from gemini_cli_investigative_prototypes.v8_adapter import normalize_v8_heapsnapshot


def test_v8_adapter_converts_minimal_snapshot() -> None:
    root = Path(__file__).resolve().parents[1]
    fixture = root / "examples" / "v8" / "minimal_sample.heapsnapshot.json"
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    normalized = normalize_v8_heapsnapshot(payload, snapshot_id="s1", timestamp_ms=0)
    assert normalized["snapshot_id"] == "s1"
    assert len(normalized["objects"]) >= 1
    assert normalized["capture_metadata"]["source_format"] == "v8.heapsnapshot"
