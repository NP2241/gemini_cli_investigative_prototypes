from __future__ import annotations

import json
from typing import Any
from urllib.request import urlopen


def parse_inspector_targets(payload: list[dict[str, Any]], target_hint: str | None = None) -> str:
    if not payload:
        raise ValueError("No Node inspector targets found.")

    if target_hint:
        hint = target_hint.lower()
        for entry in payload:
            title = str(entry.get("title", "")).lower()
            url = str(entry.get("url", "")).lower()
            if hint in title or hint in url:
                ws = entry.get("webSocketDebuggerUrl")
                if ws:
                    return str(ws)

    for entry in payload:
        ws = entry.get("webSocketDebuggerUrl")
        if ws:
            return str(ws)
    raise ValueError("Inspector targets did not include webSocketDebuggerUrl.")


def resolve_inspect_ws_url(inspect_http_url: str, target_hint: str | None = None) -> str:
    list_url = inspect_http_url.rstrip("/") + "/json/list"
    with urlopen(list_url, timeout=5) as resp:  # noqa: S310 - local dev endpoint
        payload = json.loads(resp.read().decode("utf-8"))
    if not isinstance(payload, list):
        raise ValueError("Inspector endpoint returned unexpected response.")
    return parse_inspector_targets(payload, target_hint=target_hint)
