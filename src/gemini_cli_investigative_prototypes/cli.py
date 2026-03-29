from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .heap_snapshot import format_summary_markdown, summarize_snapshot
from .perfetto_export import export_perfetto_trace
from .triage import triage_three_snapshots


def _cmd_summarize(args: argparse.Namespace) -> int:
    summary = summarize_snapshot(Path(args.input))
    if args.format == "json":
        out = json.dumps(summary, indent=2)
    else:
        out = format_summary_markdown(summary)
    if args.output:
        Path(args.output).write_text(out + ("\n" if not out.endswith("\n") else ""), encoding="utf-8")
    else:
        print(out)
    return 0


def _cmd_triage(args: argparse.Namespace) -> int:
    result = triage_three_snapshots(
        Path(args.baseline),
        Path(args.mid),
        Path(args.latest),
    )
    out = json.dumps(result, indent=2)
    if args.output:
        Path(args.output).write_text(out + "\n", encoding="utf-8")
    else:
        print(out)
    return 0


def _cmd_export_perfetto(args: argparse.Namespace) -> int:
    export_perfetto_trace(Path(args.input), Path(args.output))
    print(f"Wrote Perfetto-compatible trace JSON: {args.output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gcip",
        description="Gemini CLI investigative prototypes: heap triage and Perfetto export.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_summary = sub.add_parser("summarize-heap", help="Summarize a normalized heap snapshot.")
    p_summary.add_argument("--input", required=True, help="Path to normalized snapshot JSON.")
    p_summary.add_argument("--output", help="Optional output file.")
    p_summary.add_argument("--format", choices=["json", "markdown"], default="json")
    p_summary.set_defaults(func=_cmd_summarize)

    p_triage = sub.add_parser("triage-leaks", help="Run 3-snapshot leak triage.")
    p_triage.add_argument("--baseline", required=True, help="Baseline snapshot JSON.")
    p_triage.add_argument("--mid", required=True, help="Mid snapshot JSON.")
    p_triage.add_argument("--latest", required=True, help="Latest snapshot JSON.")
    p_triage.add_argument("--output", help="Optional JSON output file.")
    p_triage.set_defaults(func=_cmd_triage)

    p_export = sub.add_parser("export-perfetto", help="Export normalized investigation into Perfetto trace JSON.")
    p_export.add_argument("--input", required=True, help="Normalized investigation input JSON.")
    p_export.add_argument("--output", required=True, help="Trace output JSON path.")
    p_export.set_defaults(func=_cmd_export_perfetto)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
