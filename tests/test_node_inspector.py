from gemini_cli_investigative_prototypes.node_inspector import parse_inspector_targets


def test_parse_inspector_targets_uses_hint_when_present() -> None:
    payload = [
        {"title": "other", "webSocketDebuggerUrl": "ws://a"},
        {"title": "leaky_server.js", "webSocketDebuggerUrl": "ws://b"},
    ]
    ws = parse_inspector_targets(payload, target_hint="leaky_server")
    assert ws == "ws://b"


def test_parse_inspector_targets_falls_back_first_target() -> None:
    payload = [
        {"title": "first", "webSocketDebuggerUrl": "ws://first"},
        {"title": "second", "webSocketDebuggerUrl": "ws://second"},
    ]
    ws = parse_inspector_targets(payload, target_hint="not-present")
    assert ws == "ws://first"
