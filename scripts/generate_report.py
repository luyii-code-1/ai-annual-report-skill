#!/usr/bin/env python3
"""Render or merge ai_annual_report.json into the self-contained Liquid Glass HTML report."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = ROOT / "templates" / "annual_ai_report.html"


def merge_reports(base: dict, incoming: dict) -> dict:
    out = {
        "schema_version": base.get("schema_version", 1),
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(),
        "devices": dict(base.get("devices", {})),
        "buckets": dict(base.get("buckets", {})),
        "handoff": {
            "version": 1,
            "history": list(base.get("handoff", {}).get("history", [])),
        },
    }
    for dev_id, meta in incoming.get("devices", {}).items():
        existing = out["devices"].get(dev_id)
        if not existing or meta.get("last_scanned_at", "") >= existing.get("last_scanned_at", ""):
            out["buckets"] = {k: v for k, v in out["buckets"].items() if v.get("device_id") != dev_id}
            count = 0
            for k, v in incoming.get("buckets", {}).items():
                if v.get("device_id") == dev_id:
                    out["buckets"][k] = v
                    count += 1
            out["devices"][dev_id] = meta
            out["handoff"]["history"].append(
                {
                    "device_id": dev_id,
                    "action": "merge",
                    "timestamp": out["generated_at"],
                    "buckets_updated": count,
                }
            )
    return out


def render_html(report: dict, template_path: Path, out_path: Path) -> None:
    template = template_path.read_text(encoding="utf-8")
    safe_json = json.dumps(report, ensure_ascii=False).replace("</", "<\\/")
    html = template.replace("__REPORT_JSON__", safe_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge JSON reports and render annual_ai_report.html")
    parser.add_argument("inputs", nargs="+", type=Path, help="One or more ai_annual_report.json files")
    parser.add_argument("--json-out", type=Path, help="Optional path to write merged JSON")
    parser.add_argument("--html-out", type=Path, default=Path("annual_ai_report.html"), help="Output HTML path")
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE, help="HTML template path")
    args = parser.parse_args()

    merged = {"schema_version": 1, "devices": {}, "buckets": {}, "handoff": {"version": 1, "history": []}}
    for p in args.inputs:
        data = json.loads(p.read_text(encoding="utf-8"))
        merged = merge_reports(merged, data)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"JSON written: {args.json_out} ({args.json_out.stat().st_size} bytes)")

    render_html(merged, args.template, args.html_out)
    total = sum(
        b.get("input_tokens", 0)
        + b.get("output_tokens", 0)
        + b.get("cache_read_tokens", 0)
        + b.get("cache_write_tokens", 0)
        + b.get("reasoning_tokens", 0)
        for b in merged["buckets"].values()
    )
    print(f"HTML written: {args.html_out} ({args.html_out.stat().st_size} bytes) | devices={len(merged['devices'])} | total={total:,}")


if __name__ == "__main__":
    main()
