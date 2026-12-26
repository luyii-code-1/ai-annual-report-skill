# JSON Report Schema & Handoff Merge Rules

## File Structure (`ai_annual_report.json`)

```json
{
  "schema_version": 1,
  "generated_at": "2026-12-26T21:00:00+08:00",
  "devices": {
    "mac-mini": {
      "device_id": "mac-mini",
      "os": "macos",
      "arch": "aarch64",
      "last_scanned_at": "2026-12-26T21:00:00+08:00",
      "harnesses_found": ["claude-code", "codex", "opencode"],
      "notes": "antigravity detected (no local token column)"
    }
  },
  "buckets": {
    "mac-mini|2026-11-07|codex|gpt-5": {
      "device_id": "mac-mini",
      "date": "2026-11-07",
      "harness": "codex",
      "model": "gpt-5",
      "input_tokens": 12000,
      "output_tokens": 3400,
      "cache_read_tokens": 8000,
      "cache_write_tokens": 0,
      "reasoning_tokens": 500,
      "messages": 12,
      "cost_usd": 0.0
    }
  },
  "handoff": {
    "version": 1,
    "history": [
      {
        "device_id": "mac-mini",
        "action": "scan",
        "timestamp": "2026-12-26T21:00:00+08:00",
        "buckets_updated": 42
      }
    ]
  }
}
```

## Idempotent Merge Rules

1. **Same `device_id`**: Compare `last_scanned_at`. Keep the newer snapshot and replace all buckets belonging to that `device_id`.
2. **Different `device_id`**: Keep both devices and all their buckets untouched.
3. **Bucket key invariant**: Every key in `buckets` must equal `{device_id}|{date}|{harness}|{model}`.
4. **Total tokens formula**:
   - Standard harnesses (`claude-code`, `opencode`, `antigravity`, `deepseek-harness`, etc.): `input_tokens + output_tokens + cache_read_tokens + cache_write_tokens + reasoning_tokens`.
   - `codex` (where `input_tokens` already includes `cached_input_tokens` and `output_tokens` already includes `reasoning_output_tokens`): `max(input_tokens, cache_read_tokens) + output_tokens + cache_write_tokens` (uncached input = `max(0, input_tokens - cache_read_tokens)`).
5. **Privacy invariant**: Do not include prompts, message bodies, API keys, or local workspace paths in any field.
6. **Handoff action values**: `"scan"`, `"merge"`, `"remove"`, `"export"`.
7. **Chinese display units**: When rendering reports, convert magnitudes to `亿` (`>= 10^8`) and `万` (`>= 10^4`) while keeping exact raw integers inside JSON buckets.
8. **Bidirectional browser handoff**: Embed JSON inside `<script id="report-data" type="application/json">` so the HTML supports both importing multiple JSON files and exporting the merged `ai_annual_report.json` or a refreshed standalone `annual_ai_report.html`.
