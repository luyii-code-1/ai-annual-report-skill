#!/usr/bin/env python3
"""Zero-dependency local AI Harness token scanner with idempotent handoff merge."""

import argparse
import json
import os
import platform
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


def default_device_id() -> str:
    host = os.environ.get("HOSTNAME") or os.environ.get("COMPUTERNAME") or platform.node()
    if host:
        return host.split(".")[0].lower()
    return f"{platform.system().lower()}-{platform.machine().lower()}"


def add_bucket(
    buckets: Dict[str, dict],
    device_id: str,
    date: str,
    harness: str,
    model: str,
    input_tokens: int = 0,
    output_tokens: int = 0,
    cache_read: int = 0,
    cache_write: int = 0,
    reasoning: int = 0,
    messages: int = 1,
    cost_usd: float = 0.0,
) -> None:
    if input_tokens + output_tokens + cache_read + cache_write + reasoning <= 0:
        return
    key = f"{device_id}|{date}|{harness}|{model}"
    if key not in buckets:
        buckets[key] = {
            "device_id": device_id,
            "date": date,
            "harness": harness,
            "model": model,
            "input_tokens": 0,
            "output_tokens": 0,
            "cache_read_tokens": 0,
            "cache_write_tokens": 0,
            "reasoning_tokens": 0,
            "messages": 0,
            "cost_usd": 0.0,
        }
    b = buckets[key]
    b["input_tokens"] += int(input_tokens)
    b["output_tokens"] += int(output_tokens)
    b["cache_read_tokens"] += int(cache_read)
    b["cache_write_tokens"] += int(cache_write)
    b["reasoning_tokens"] += int(reasoning)
    b["messages"] += int(messages)
    b["cost_usd"] += float(cost_usd)


def parse_date(ts: str | None) -> str:
    if isinstance(ts, str) and len(ts) >= 10:
        return ts[:10]
    return datetime.now().strftime("%Y-%m-%d")


def scan_claude(root: Path, device_id: str, buckets: Dict[str, dict]) -> int:
    count = 0
    for path in root.rglob("*.jsonl"):
        try:
            with path.open("r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if '"usage"' not in line:
                        continue
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    msg = obj.get("message") if isinstance(obj.get("message"), dict) else {}
                    usage = msg.get("usage") or obj.get("usage")
                    if not isinstance(usage, dict):
                        continue
                    add_bucket(
                        buckets,
                        device_id,
                        parse_date(obj.get("timestamp")),
                        "claude-code",
                        str(msg.get("model") or "unknown"),
                        usage.get("input_tokens", 0) or 0,
                        usage.get("output_tokens", 0) or 0,
                        usage.get("cache_read_input_tokens", 0) or 0,
                        usage.get("cache_creation_input_tokens", 0) or 0,
                    )
                    count += 1
        except OSError:
            continue
    return count


def scan_codex(root: Path, device_id: str, buckets: Dict[str, dict]) -> int:
    count = 0
    for path in root.rglob("*.jsonl"):
        current_model = "codex-default"
        try:
            with path.open("r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    payload = obj.get("payload") if isinstance(obj.get("payload"), dict) else {}
                    model = payload.get("model") or obj.get("model")
                    if isinstance(model, str) and model:
                        current_model = model
                    info = payload.get("info") if isinstance(payload.get("info"), dict) else {}
                    usage = info.get("last_token_usage") or payload.get("usage") or obj.get("usage")
                    if not isinstance(usage, dict):
                        continue
                    add_bucket(
                        buckets,
                        device_id,
                        parse_date(obj.get("timestamp")),
                        "codex",
                        current_model,
                        usage.get("input_tokens", 0) or 0,
                        usage.get("output_tokens", 0) or 0,
                        (usage.get("cached_input_tokens") or usage.get("cache_read_input_tokens") or 0),
                        0,
                        usage.get("reasoning_output_tokens", 0) or 0,
                    )
                    count += 1
        except OSError:
            continue
    return count


def scan_opencode(db_path: Path, device_id: str, buckets: Dict[str, dict]) -> int:
    count = 0
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        rows = conn.execute("SELECT data FROM message").fetchall()
        conn.close()
    except sqlite3.Error:
        return 0
    for (raw,) in rows:
        try:
            obj = json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            continue
        if obj.get("role") != "assistant":
            continue
        tok = obj.get("tokens")
        if not isinstance(tok, dict):
            continue
        cache = tok.get("cache") if isinstance(tok.get("cache"), dict) else {}
        ms = (obj.get("time") or {}).get("created") or 0
        date = datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d") if ms > 0 else parse_date(None)
        add_bucket(
            buckets,
            device_id,
            date,
            "opencode",
            str(obj.get("modelID") or "unknown"),
            tok.get("input", 0) or 0,
            tok.get("output", 0) or 0,
            cache.get("read", 0) or 0,
            cache.get("write", 0) or 0,
            tok.get("reasoning", 0) or 0,
            cost_usd=float(obj.get("cost") or 0.0),
        )
        count += 1
    return count


def scan_all(device_id: str) -> tuple[Dict[str, dict], List[str]]:
    home = Path.home()
    buckets: Dict[str, dict] = {}
    found: List[str] = []

    claude_dir = home / ".claude" / "projects"
    if claude_dir.exists() and scan_claude(claude_dir, device_id, buckets) > 0:
        found.append("claude-code")

    codex_dir = home / ".codex" / "sessions"
    if codex_dir.exists() and scan_codex(codex_dir, device_id, buckets) > 0:
        found.append("codex")

    opencode_candidates = [home / ".local" / "share" / "opencode" / "opencode.db"]
    local_app = os.environ.get("LOCALAPPDATA")
    if local_app:
        opencode_candidates.append(Path(local_app) / "opencode" / "opencode.db")
    for db in opencode_candidates:
        if db.exists() and scan_opencode(db, device_id, buckets) > 0:
            found.append("opencode")
            break

    # Directory detection for additional harnesses
    for name, paths in [
        ("antigravity", [home / ".gemini" / "antigravity" / "conversation_summaries.db"]),
        ("deepseek-harness", [home / ".deepseek", home / "Library" / "Application Support" / "DeepSeek Harness"]),
        ("workbuddy", [home / ".workbuddy"]),
        ("grok-build", [home / ".grok", home / ".grok-build"]),
        ("cline", [home / ".cline"]),
        ("pi", [home / ".pi"]),
    ]:
        if any(p.exists() for p in paths) and name not in found:
            found.append(f"{name} (detected)")

    return buckets, found


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan local AI Harness token usage into ai_annual_report.json")
    parser.add_argument("--out", type=Path, default=Path("ai_annual_report.json"), help="Output JSON report path")
    parser.add_argument("--device-id", type=str, default=None, help="Unique device identifier")
    parser.add_argument("--html-out", type=Path, default=None, help="Optional HTML output path")
    args = parser.parse_args()

    dev_id = args.device_id or default_device_id()
    if args.out.exists():
        report = json.loads(args.out.read_text(encoding="utf-8"))
    else:
        report = {"schema_version": 1, "generated_at": now_iso(), "devices": {}, "buckets": {}, "handoff": {"version": 1, "history": []}}

    fresh, found = scan_all(dev_id)
    ts = now_iso()
    report["buckets"] = {k: v for k, v in report.get("buckets", {}).items() if v.get("device_id") != dev_id}
    report["buckets"].update(fresh)
    report.setdefault("devices", {})[dev_id] = {
        "device_id": dev_id,
        "os": platform.system().lower().replace("darwin", "macos"),
        "arch": platform.machine().lower(),
        "last_scanned_at": ts,
        "harnesses_found": found,
    }
    report.setdefault("handoff", {"version": 1, "history": []})["history"].append(
        {"device_id": dev_id, "action": "scan", "timestamp": ts, "buckets_updated": len(fresh)}
    )
    report["generated_at"] = ts

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Scanned '{dev_id}' | harnesses={found} | buckets={len(fresh)} | saved={args.out}")

    if args.html_out:
        from generate_report import DEFAULT_TEMPLATE, render_html

        render_html(report, DEFAULT_TEMPLATE, args.html_out)
        print(f"HTML generated: {args.html_out}")


if __name__ == "__main__":
    main()
