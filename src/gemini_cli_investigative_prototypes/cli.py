from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .capture import capture_three_snapshots_workflow
from .evaluation import evaluate_reduction
from .heap_snapshot import format_summary_markdown, summarize_snapshot
from .perfetto_export import export_perfetto_trace
from .reduction import benchmark_reduction, reduce_investigation_bundle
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


def _cmd_capture_three_snapshots(args: argparse.Namespace) -> int:
    labels = [label.strip() for label in args.labels.split(",") if label.strip()]
    if len(labels) != 3:
        raise ValueError("--labels must contain exactly 3 comma-separated values.")

    result = capture_three_snapshots_workflow(
        output_dir=Path(args.output_dir),
        labels=labels,
        interval_sec=float(args.interval_sec),
        inspect_ws_url=args.inspect_ws_url,
        inspect_http_url=args.inspect_http_url,
        inspect_target_hint=args.inspect_target_hint,
        simulate_input_dir=Path(args.simulate_input_dir) if args.simulate_input_dir else None,
    )
    print(f"Wrote investigation bundle: {result['bundle_dir']}")
    return 0


def _cmd_reduce_investigation(args: argparse.Namespace) -> int:
    result = reduce_investigation_bundle(
        input_bundle_path=Path(args.input_bundle),
        output_dir=Path(args.output_dir),
        top_k=int(args.top_k),
        baseline_bundle_path=Path(args.baseline_bundle) if args.baseline_bundle else None,
    )
    print(f"Wrote query results: {result['query_results_path']}")
    print(f"Wrote LLM summary: {result['llm_summary_path']}")
    print(f"Wrote reduction report: {result['reduction_report_path']}")
    return 0


def _cmd_benchmark_reduction(args: argparse.Namespace) -> int:
    result = benchmark_reduction(
        input_bundle_path=Path(args.input_bundle),
        output_path=Path(args.output),
        top_k=int(args.top_k),
        baseline_bundle_path=Path(args.baseline_bundle) if args.baseline_bundle else None,
    )
    print(f"Wrote benchmark report: {result['benchmark_path']}")
    return 0


def _cmd_evaluate_reduction(args: argparse.Namespace) -> int:
    result = evaluate_reduction(output_dir=Path(args.output_dir))
    print(f"Wrote evaluation metrics: {Path(args.output_dir) / 'evaluation_metrics.json'}")
    print(f"Wrote evaluation report: {Path(args.output_dir) / 'evaluation_report.md'}")
    print(
        "Average byte/token reduction ratios: "
        f"{result['average_byte_reduction_ratio']} / {result['average_token_reduction_ratio']}"
    )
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

    p_capture = sub.add_parser(
        "capture-three-snapshots",
        help="Capture 3 snapshots (live via CDP or simulated fixtures) and emit investigation bundle.",
    )
    p_capture.add_argument("--output-dir", required=True, help="Output bundle directory.")
    p_capture.add_argument(
        "--labels",
        default="baseline,mid,latest",
        help="Comma-separated labels for the three snapshots.",
    )
    p_capture.add_argument(
        "--interval-sec",
        default=5.0,
        type=float,
        help="Interval in seconds between captures for live mode.",
    )
    p_capture.add_argument(
        "--inspect-ws-url",
        help="Node inspector websocket URL (CDP). Enables real live capture mode.",
    )
    p_capture.add_argument(
        "--inspect-http-url",
        help="Node inspector base URL (for example http://127.0.0.1:9229) to auto-resolve websocket target.",
    )
    p_capture.add_argument(
        "--inspect-target-hint",
        help="Optional substring to match target title/url when resolving inspector websocket target.",
    )
    p_capture.add_argument(
        "--simulate-input-dir",
        help="Directory containing fixture snapshots for deterministic simulated capture mode.",
    )
    p_capture.set_defaults(func=_cmd_capture_three_snapshots)

    p_reduce = sub.add_parser(
        "reduce-investigation",
        help="Run deterministic query-pack reductions over an investigation bundle.",
    )
    p_reduce.add_argument("--input-bundle", required=True, help="Path to investigation_bundle.json")
    p_reduce.add_argument("--output-dir", required=True, help="Output directory for reduction artifacts.")
    p_reduce.add_argument("--top-k", type=int, default=5, help="Max survivors per query.")
    p_reduce.add_argument(
        "--baseline-bundle",
        help="Optional baseline investigation bundle for anomaly-vs-baseline query.",
    )
    p_reduce.set_defaults(func=_cmd_reduce_investigation)

    p_bench = sub.add_parser(
        "benchmark-reduction",
        help="Generate simple size/token-proxy benchmark for reduction layer.",
    )
    p_bench.add_argument("--input-bundle", required=True, help="Path to investigation_bundle.json")
    p_bench.add_argument("--output", required=True, help="Benchmark markdown output path.")
    p_bench.add_argument("--top-k", type=int, default=5, help="Max survivors per query.")
    p_bench.add_argument(
        "--baseline-bundle",
        help="Optional baseline investigation bundle for anomaly-vs-baseline query.",
    )
    p_bench.set_defaults(func=_cmd_benchmark_reduction)

    p_eval = sub.add_parser(
        "evaluate-reduction",
        help="Run reproducible multi-scenario evaluation for reduction/query layer.",
    )
    p_eval.add_argument(
        "--output-dir",
        required=True,
        help="Directory where evaluation_metrics.json and evaluation_report.md are written.",
    )
    p_eval.set_defaults(func=_cmd_evaluate_reduction)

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
