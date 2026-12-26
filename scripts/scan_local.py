#!/usr/bin/env python3
"""Zero-dependency local AI Harness token scanner with dedup, .zst, CC Switch, and handoff merge."""

import argparse
import io
import json
import os
import platform
import shutil
import sqlite3
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple


CC_SWITCH_APP_MAP = {
    "claude": "claude-code",
    "claude-desktop": "claude-code",
    "claude-code": "claude-code",
    "codex": "codex",
    "opencode": "opencode",
    "agy": "antigravity",
    "antigravity": "antigravity",
    "dsh": "deepseek-harness",
    "deepseek-harness": "deepseek-harness",
    "openclaw": "openclaw",
    "workbuddy": "workbuddy",
    "grok": "grok-build",
    "grok-build": "grok-build",
    "cline": "cline",
    "pi": "pi",
}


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


def bucket_effective_total(b: dict) -> int:
    inp = int(b.get("input_tokens", 0) or 0)
    out = int(b.get("output_tokens", 0) or 0)
    cr = int(b.get("cache_read_tokens", 0) or 0)
    cw = int(b.get("cache_write_tokens", 0) or 0)
    reas = int(b.get("reasoning_tokens", 0) or 0)
    if b.get("harness") == "codex":
        # Codex input_tokens already includes cached_input_tokens; output_tokens already includes reasoning_output_tokens
        return max(inp, cr) + out + cw
    return inp + out + cr + cw + reas


def parse_date(ts: Optional[str]) -> str:
    if isinstance(ts, str) and len(ts) >= 10:
        return ts[:10]
    return datetime.now().strftime("%Y-%m-%d")


def _timestamp_to_local_date(val) -> str:
    if isinstance(val, (int, float)):
        sec = val / 1000.0 if val > 1e12 else float(val)
        return datetime.fromtimestamp(sec, tz=timezone.utc).astimezone().strftime("%Y-%m-%d")
    if isinstance(val, str):
        if len(val) >= 10 and val[4] == "-" and val[7] == "-":
            if "T" in val and (val.endswith("Z") or "+" in val[10:]):
                try:
                    dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
                    return dt.astimezone().strftime("%Y-%m-%d")
                except ValueError:
                    pass
            return val[:10]
    return datetime.now().strftime("%Y-%m-%d")


def iter_jsonl_lines(path: Path):
    """Yield UTF-8 lines from plain .jsonl or compressed .jsonl.zst/.jsonl.zstd files."""
    if path.suffix in (".zst", ".zstd"):
        try:
            import zstandard  # type: ignore

            with path.open("rb") as fh:
                reader = zstandard.ZstdDecompressor().stream_reader(fh)
                text_stream = io.TextIOWrapper(reader, encoding="utf-8", errors="ignore")
                for line in text_stream:
                    yield line
            return
        except ImportError:
            pass
        zstd_bin = shutil.which("zstd")
        if not zstd_bin:
            return
        proc = subprocess.Popen(
            [zstd_bin, "-dc", str(path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
        try:
            if proc.stdout:
                for line in proc.stdout:
                    yield line
        finally:
            proc.wait()
        return

    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            yield line


def scan_claude(root: Path, device_id: str, buckets: Dict[str, dict]) -> int:
    """Scan Claude Code JSONL logs, deduplicating streaming chunks/copies globally by message.id."""
    by_msg_id: Dict[str, list] = {}
    fallback: List[list] = []

    for path in sorted(root.rglob("*.jsonl")):
        try:
            for line in iter_jsonl_lines(path):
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
                inp = int(usage.get("input_tokens", 0) or 0)
                out = int(usage.get("output_tokens", 0) or 0)
                cr = int(usage.get("cache_read_input_tokens", 0) or 0)
                cw = int(usage.get("cache_creation_input_tokens", 0) or 0)
                if inp + out + cr + cw <= 0:
                    continue
                date = parse_date(obj.get("timestamp"))
                model = str(msg.get("model") or "unknown")
                mid = msg.get("id")
                if mid:
                    if mid not in by_msg_id:
                        by_msg_id[mid] = [date, model, inp, out, cr, cw]
                    else:
                        cur = by_msg_id[mid]
                        cur[2] = max(cur[2], inp)
                        cur[3] = max(cur[3], out)
                        cur[4] = max(cur[4], cr)
                        cur[5] = max(cur[5], cw)
                        if cur[1] in ("", "unknown") and model not in ("", "unknown"):
                            cur[1] = model
                else:
                    fallback.append([date, model, inp, out, cr, cw])
        except OSError:
            continue

    records = list(by_msg_id.values()) + fallback
    for date, model, inp, out, cr, cw in records:
        add_bucket(buckets, device_id, date, "claude-code", model, inp, out, cr, cw)
    return len(records)


def scan_codex(roots: List[Path], device_id: str, buckets: Dict[str, dict]) -> Tuple[int, int]:
    """Scan Codex .jsonl and .jsonl.zst logs without double-counting token_usage_record vs token_count.

    Returns (counted_responses, skipped_compressed_files).
    """
    seen_response_ids = set()
    counted = 0
    skipped_zst = 0
    has_zst = shutil.which("zstd") is not None
    if not has_zst:
        try:
            import zstandard  # noqa: F401

            has_zst = True
        except ImportError:
            has_zst = False

    files: List[Path] = []
    for root in roots:
        if root.exists():
            files.extend(sorted(p for p in root.rglob("*") if p.is_file() and (p.suffix == ".jsonl" or p.name.endswith(".jsonl.zst") or p.name.endswith(".jsonl.zstd"))))

    for path in files:
        if path.suffix in (".zst", ".zstd") and not has_zst:
            skipped_zst += 1
            continue
        tur_records = []
        tc_records = []
        current_model = "codex-default"
        prev_total = None
        try:
            for line in iter_jsonl_lines(path):
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                otype = obj.get("type")
                payload = obj.get("payload") if isinstance(obj.get("payload"), dict) else {}
                ptype = payload.get("type")
                model = payload.get("model") or obj.get("model")
                if isinstance(model, str) and model:
                    current_model = model
                date = parse_date(obj.get("timestamp"))

                if otype == "token_usage_record":
                    usage = payload.get("usage") or obj.get("usage")
                    if not isinstance(usage, dict):
                        continue
                    rid = payload.get("response_id")
                    if rid and rid in seen_response_ids:
                        continue
                    if rid:
                        seen_response_ids.add(rid)
                    tur_records.append((
                        date,
                        str(payload.get("model") or current_model),
                        int(usage.get("input_tokens", 0) or 0),
                        int(usage.get("output_tokens", 0) or 0),
                        int(usage.get("cached_input_tokens") or usage.get("cache_read_input_tokens") or 0),
                        int(usage.get("cache_write_input_tokens", 0) or 0),
                        int(usage.get("reasoning_output_tokens", 0) or 0),
                    ))
                elif otype == "event_msg" and ptype == "token_count":
                    info = payload.get("info") if isinstance(payload.get("info"), dict) else {}
                    usage = info.get("last_token_usage")
                    if not isinstance(usage, dict):
                        continue
                    tot = info.get("total_token_usage")
                    tot_key = (
                        tot.get("input_tokens"),
                        tot.get("output_tokens"),
                        tot.get("cached_input_tokens"),
                        tot.get("reasoning_output_tokens"),
                    ) if isinstance(tot, dict) else None
                    if tot_key is not None and tot_key == prev_total:
                        continue
                    prev_total = tot_key
                    tc_records.append((
                        date,
                        current_model,
                        int(usage.get("input_tokens", 0) or 0),
                        int(usage.get("output_tokens", 0) or 0),
                        int(usage.get("cached_input_tokens") or usage.get("cache_read_input_tokens") or 0),
                        int(usage.get("cache_write_input_tokens", 0) or 0),
                        int(usage.get("reasoning_output_tokens", 0) or 0),
                    ))
                elif not otype:
                    # Fallback for legacy Codex log entries without event wrapper
                    info = payload.get("info") if isinstance(payload.get("info"), dict) else {}
                    usage = info.get("last_token_usage") or payload.get("usage") or obj.get("usage")
                    if isinstance(usage, dict):
                        tc_records.append((
                            date,
                            current_model,
                            int(usage.get("input_tokens", 0) or 0),
                            int(usage.get("output_tokens", 0) or 0),
                            int(usage.get("cached_input_tokens") or usage.get("cache_read_input_tokens") or 0),
                            int(usage.get("cache_write_input_tokens", 0) or 0),
                            int(usage.get("reasoning_output_tokens", 0) or 0),
                        ))
        except OSError:
            continue

        chosen = tur_records if tur_records else tc_records
        for date, m, inp, out, cr, cw, reas in chosen:
            if inp + out + cr + cw + reas > 0:
                add_bucket(buckets, device_id, date, "codex", m, inp, out, cr, cw, reas)
                counted += 1

    return counted, skipped_zst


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
        inp = int(tok.get("input", 0) or 0)
        out = int(tok.get("output", 0) or 0)
        cr = int(cache.get("read", 0) or 0)
        cw = int(cache.get("write", 0) or 0)
        reas = int(tok.get("reasoning", 0) or 0)
        if inp + out + cr + cw + reas <= 0:
            continue
        add_bucket(
            buckets,
            device_id,
            date,
            "opencode",
            str(obj.get("modelID") or "unknown"),
            inp,
            out,
            cr,
            cw,
            reas,
            1,
            float(obj.get("cost") or 0.0),
        )
        count += 1
    return count


def scan_cc_switch(db_path: Path, device_id: str) -> Tuple[Dict[str, dict], List[str]]:
    """Read aggregated numeric usage from CC Switch's SQLite database (rollups + proxy_request_logs).

    Respects input_token_semantics:
      - sem == 1: input_tokens includes cache_read_tokens
      - sem in (0, 2): input_tokens excludes cache_read_tokens
    Normalizes Codex buckets to inclusive input_tokens so downstream cost and context formulas match raw logs.
    """
    buckets: Dict[str, dict] = {}
    found_set = set()
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}

        def ingest_row(app_type: str, date: str, model: str, sem: int, reqs: int, inp: int, out: int, cr: int, cw: int, cost: float) -> None:
            harness = CC_SWITCH_APP_MAP.get(str(app_type or "").lower(), str(app_type or "unknown").lower())
            model_name = str(model or "unknown").strip() or "unknown"
            uncached_in = max(0, inp - cr) if sem == 1 else inp
            if uncached_in + out + cr + cw <= 0:
                return
            # Store Codex in inclusive input format (matching Codex session logs and template cost/total logic)
            stored_in = (uncached_in + cr) if harness == "codex" else uncached_in
            add_bucket(
                buckets,
                device_id,
                date,
                harness,
                model_name,
                stored_in,
                out,
                cr,
                cw,
                0,
                reqs,
                cost,
            )
            found_set.add(harness)

        if "usage_daily_rollups" in tables:
            rows = conn.execute(
                """
                SELECT date, app_type, model, COALESCE(input_token_semantics, 0),
                       COALESCE(request_count, 0),
                       COALESCE(input_tokens, 0),
                       COALESCE(output_tokens, 0),
                       COALESCE(cache_read_tokens, 0),
                       COALESCE(cache_creation_tokens, 0),
                       COALESCE(total_cost_usd, 0.0)
                FROM usage_daily_rollups
                """
            ).fetchall()
            for d, app, model, sem, reqs, inp, out, cr, cw, cost in rows:
                ingest_row(app, str(d)[:10], model, int(sem), int(reqs), int(inp), int(out), int(cr), int(cw), float(cost))

        if "proxy_request_logs" in tables:
            rows = conn.execute(
                """
                SELECT created_at, app_type, model, COALESCE(input_token_semantics, 0),
                       COALESCE(input_tokens, 0),
                       COALESCE(output_tokens, 0),
                       COALESCE(cache_read_tokens, 0),
                       COALESCE(cache_creation_tokens, 0),
                       COALESCE(total_cost_usd, 0.0)
                FROM proxy_request_logs
                """
            ).fetchall()
            for created_at, app, model, sem, inp, out, cr, cw, cost in rows:
                ingest_row(app, _timestamp_to_local_date(created_at), model, int(sem), 1, int(inp), int(out), int(cr), int(cw), float(cost))
    finally:
        conn.close()

    return buckets, sorted(found_set)


def scan_all(device_id: str) -> Tuple[Dict[str, dict], List[str], List[str]]:
    home = Path.home()
    appdata = Path(os.environ["APPDATA"]) if os.environ.get("APPDATA") else None
    local_app = Path(os.environ["LOCALAPPDATA"]) if os.environ.get("LOCALAPPDATA") else None

    buckets: Dict[str, dict] = {}
    found: List[str] = []
    notes: List[str] = []

    claude_dir = home / ".claude" / "projects"
    if claude_dir.exists() and scan_claude(claude_dir, device_id, buckets) > 0:
        found.append("claude-code")

    codex_roots = [home / ".codex" / "sessions", home / ".codex" / "archived_sessions"]
    if any(r.exists() for r in codex_roots):
        x_cnt, skipped_zst = scan_codex(codex_roots, device_id, buckets)
        if x_cnt > 0:
            found.append("codex")
        if skipped_zst > 0:
            notes.append(f"skipped {skipped_zst} compressed Codex .zst files (install zstandard or zstd CLI to include)")

    opencode_candidates = [home / ".local" / "share" / "opencode" / "opencode.db"]
    if local_app:
        opencode_candidates.append(local_app / "opencode" / "opencode.db")
    for db in opencode_candidates:
        if db.exists() and scan_opencode(db, device_id, buckets) > 0:
            found.append("opencode")
            break

    # Directory detection for additional harnesses
    for name, paths in [
        ("antigravity", [home / ".gemini" / "antigravity" / "conversation_summaries.db"]),
        (
            "deepseek-harness",
            [
                home / ".dsh",
                home / ".deepseek",
                home / "Library" / "Application Support" / "DeepSeek Harness",
                *([appdata / "DeepSeek Harness", appdata / "@deepseek-ai" / "dsh-desktop"] if appdata else []),
            ],
        ),
        ("openclaw", [home / ".openclaw" / "agents"]),
        ("workbuddy", [home / ".workbuddy"]),
        ("grok-build", [home / ".grok", home / ".grok-build"]),
        ("cline", [home / ".cline"]),
        ("pi", [home / ".pi"]),
    ]:
        if any(p.exists() for p in paths) and name not in found:
            found.append(f"{name} (detected)")

    return buckets, found, notes


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan local AI Harness token usage into ai_annual_report.json")
    parser.add_argument("--out", type=Path, default=Path("ai_annual_report.json"), help="Output JSON report path")
    parser.add_argument("--device-id", type=str, default=None, help="Unique device identifier")
    parser.add_argument("--html-out", type=Path, default=None, help="Optional HTML output path")
    parser.add_argument(
        "--from-cc-switch",
        nargs="?",
        const=str(Path.home() / ".cc-switch" / "cc-switch.db"),
        default=None,
        help="Read aggregated usage from CC Switch SQLite database (defaults to ~/.cc-switch/cc-switch.db)",
    )
    args = parser.parse_args()

    dev_id = args.device_id or default_device_id()
    if args.out.exists():
        report = json.loads(args.out.read_text(encoding="utf-8"))
    else:
        report = {"schema_version": 1, "generated_at": now_iso(), "devices": {}, "buckets": {}, "handoff": {"version": 1, "history": []}}

    notes: List[str] = []
    if args.from_cc_switch:
        cc_db = Path(args.from_cc_switch).expanduser()
        if not cc_db.exists():
            raise SystemExit(f"CC Switch database not found: {cc_db}")
        fresh, found = scan_cc_switch(cc_db, dev_id)
        notes.append("source: cc-switch (rollups + proxy_request_logs, deduped by input_token_semantics)")
    else:
        fresh, found, notes = scan_all(dev_id)

    ts = now_iso()
    report["buckets"] = {k: v for k, v in report.get("buckets", {}).items() if v.get("device_id") != dev_id}
    report["buckets"].update(fresh)
    dev_meta = {
        "device_id": dev_id,
        "os": platform.system().lower().replace("darwin", "macos"),
        "arch": platform.machine().lower(),
        "last_scanned_at": ts,
        "harnesses_found": found,
    }
    if notes:
        dev_meta["notes"] = "; ".join(notes)
    report.setdefault("devices", {})[dev_id] = dev_meta
    report.setdefault("handoff", {"version": 1, "history": []})["history"].append(
        {"device_id": dev_id, "action": "scan", "timestamp": ts, "buckets_updated": len(fresh)}
    )
    report["generated_at"] = ts

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    total_eff = sum(bucket_effective_total(b) for b in fresh.values())
    print(f"Scanned '{dev_id}' | harnesses={found} | buckets={len(fresh)} | total={total_eff:,} | saved={args.out}")
    if notes:
        print(f"Notes: {'; '.join(notes)}")

    if args.html_out:
        from generate_report import DEFAULT_TEMPLATE, render_html

        render_html(report, DEFAULT_TEMPLATE, args.html_out)
        print(f"HTML generated: {args.html_out}")


if __name__ == "__main__":
    main()
