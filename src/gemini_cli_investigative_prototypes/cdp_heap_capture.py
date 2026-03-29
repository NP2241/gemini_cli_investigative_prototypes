from __future__ import annotations

import json
from typing import Any

import websocket


class CdpSession:
    def __init__(self, ws_url: str, timeout_sec: float = 30.0) -> None:
        self._ws = websocket.create_connection(ws_url, timeout=timeout_sec)
        self._next_id = 1

    def close(self) -> None:
        self._ws.close()

    def _send(self, method: str, params: dict[str, Any] | None = None) -> int:
        request_id = self._next_id
        self._next_id += 1
        payload: dict[str, Any] = {"id": request_id, "method": method}
        if params:
            payload["params"] = params
        self._ws.send(json.dumps(payload))
        return request_id

    def _recv(self) -> dict[str, Any]:
        raw = self._ws.recv()
        return json.loads(raw)

    def call(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        request_id = self._send(method, params)
        while True:
            msg = self._recv()
            if msg.get("id") != request_id:
                continue
            if "error" in msg:
                raise RuntimeError(f"CDP error for {method}: {msg['error']}")
            return msg.get("result", {})

    def take_heap_snapshot(self) -> str:
        self.call("HeapProfiler.enable")
        request_id = self._send("HeapProfiler.takeHeapSnapshot", {"reportProgress": False})
        chunks: list[str] = []
        while True:
            msg = self._recv()
            method = msg.get("method")
            if method == "HeapProfiler.addHeapSnapshotChunk":
                chunks.append(msg.get("params", {}).get("chunk", ""))
                continue
            if msg.get("id") == request_id:
                if "error" in msg:
                    raise RuntimeError(
                        f"CDP error for HeapProfiler.takeHeapSnapshot: {msg['error']}"
                    )
                break
        return "".join(chunks)
