# Harness Discovery & Parsing Hints

Probe only directories that exist. Record missing harnesses silently or as `not_found`.

| Harness | Typical macOS / Linux Paths | Typical Windows Paths | Format & Token Fields |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude/projects/**/*.jsonl` | `%USERPROFILE%\.claude\projects\**\*.jsonl` | JSONL; deduplicate streaming chunks/copies globally by `message.id` (take max per field); `message.usage`: `input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`. |
| **Codex** | `~/.codex/sessions/**/*.jsonl(.zst)` | `%USERPROFILE%\.codex\sessions\**\*.jsonl(.zst)` | JSONL (and `.jsonl.zst` in `sessions` / `archived_sessions`); prefer `token_usage_record` (deduped by `response_id`, explicit `payload.model`) to avoid 2x counting with `event_msg/token_count`; `input_tokens` includes `cached_input_tokens` and `output_tokens` includes `reasoning_output_tokens`. |
| **OpenCode** | `~/.local/share/opencode/opencode.db` | `%LOCALAPPDATA%\opencode\opencode.db` | SQLite (`message` table, `data` JSON where `role == "assistant"`): `tokens.input`, `tokens.output`, `tokens.reasoning`, `tokens.cache.read`, `tokens.cache.write`, `modelID`, `cost`, `time.created` (ms). |
| **Antigravity** | `~/.gemini/antigravity/` | `%USERPROFILE%\.gemini\antigravity\` | `conversation_summaries.db` tracks conversations/steps; mark as `detected` unless read via `--from-cc-switch`. |
| **DeepSeek Harness** | `~/Library/Application Support/DeepSeek Harness`, `~/.deepseek`, `~/.dsh` | `%APPDATA%\DeepSeek Harness`, `%APPDATA%\@deepseek-ai\dsh-desktop`, `%USERPROFILE%\.dsh` | `.jsonl.zstd` sessions; mark as `detected` unless read via `--from-cc-switch`. |
| **OpenClaw** | `~/.openclaw/agents` | `%USERPROFILE%\.openclaw\agents` | Inspect local logs if non-zero tokens exist; otherwise mark as `detected`. |
| **CC Switch (optional)** | `~/.cc-switch/cc-switch.db` | `%USERPROFILE%\.cc-switch\cc-switch.db` | Pass `--from-cc-switch` to `scan_local.py` to read `usage_daily_rollups` + `proxy_request_logs` (deduped via `input_token_semantics`, preserving compressed/archived/historical sessions). |
| **Workbuddy** | `~/.workbuddy` | `%USERPROFILE%\.workbuddy` | Inspect local logs/JSON if present. |
| **Grok Build** | `~/.grok`, `~/.grok-build` | `%USERPROFILE%\.grok` | Inspect local logs/JSON if present. |
| **Cline / Pi** | `~/.cline`, `~/.pi` | `%USERPROFILE%\.cline`, `%USERPROFILE%\.pi` | Inspect local logs/JSON if present. |

## Handoff Prompt Template (for the Next Computer)

Either click **「一键复制（指令 + JSON 报表）」** inside `annual_ai_report.html`, or copy `ai_annual_report.json` to the next machine and paste:

> 请从公开仓库 https://github.com/luyii-code-1/ai-annual-report-skill 读取 `SKILL.md`，基于随附的 `ai_annual_report.json` 做 handoff 续接：扫描本机所有 Harness（使用新的 `device_id`），幂等合并后重新生成中文单位的液态玻璃 B 站风格年度报告 `annual_ai_report.html`。
