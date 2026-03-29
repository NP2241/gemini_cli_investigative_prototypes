from __future__ import annotations

from collections import defaultdict
from typing import Any


def normalize_v8_heapsnapshot(
    snapshot: dict[str, Any],
    *,
    snapshot_id: str,
    timestamp_ms: int,
) -> dict[str, Any]:
    meta = snapshot.get("snapshot", {}).get("meta", {})
    node_fields = list(meta.get("node_fields", []))
    edge_fields = list(meta.get("edge_fields", []))
    nodes = list(snapshot.get("nodes", []))
    edges = list(snapshot.get("edges", []))
    strings = list(snapshot.get("strings", []))

    if not node_fields or not edge_fields or not nodes:
        raise ValueError("Input is not a supported V8 heap snapshot subset.")

    node_field_count = len(node_fields)
    edge_field_count = len(edge_fields)
    idx_name = node_fields.index("name")
    idx_self_size = node_fields.index("self_size")
    idx_edge_count = node_fields.index("edge_count")
    idx_to_node = edge_fields.index("to_node")

    node_count = len(nodes) // node_field_count
    inbound = defaultdict(int)
    outbound = defaultdict(int)
    object_rows: list[dict[str, Any]] = []

    for ordinal in range(node_count):
        base = ordinal * node_field_count
        name_idx = int(nodes[base + idx_name])
        class_name = strings[name_idx] if 0 <= name_idx < len(strings) else "Unknown"
        self_size = int(nodes[base + idx_self_size])
        edge_count = int(nodes[base + idx_edge_count])
        object_rows.append(
            {
                "ordinal": ordinal,
                "class_name": class_name,
                "self_size": self_size,
                # Retained size is not directly available in this scoped adapter.
                "retained_size": self_size,
                "edge_count": edge_count,
            }
        )

    edge_cursor = 0
    for row in object_rows:
        src = row["ordinal"]
        for _ in range(row["edge_count"]):
            to_node_offset = int(edges[edge_cursor + idx_to_node])
            dst = to_node_offset // node_field_count
            outbound[src] += 1
            inbound[dst] += 1
            edge_cursor += edge_field_count

    objects = []
    for row in object_rows:
        ordinal = row["ordinal"]
        objects.append(
            {
                "id": f"v8_{ordinal}",
                "class_name": row["class_name"],
                "self_size": row["self_size"],
                "retained_size": row["retained_size"],
                "references_out": outbound[ordinal],
                "references_in": inbound[ordinal],
            }
        )

    return {
        "snapshot_id": snapshot_id,
        "timestamp_ms": timestamp_ms,
        "objects": objects,
        "capture_metadata": {
            "source_format": "v8.heapsnapshot",
            "adapter": "minimal_v8_subset",
            "retained_size_mode": "approximated_from_self_size",
        },
    }
