# Harness Discovery & Parsing Hints

Probe only directories that exist. Record missing harnesses silently or as `not_found`.

| Harness | Typical macOS / Linux Paths | Typical Windows Paths | Format & Token Fields |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude/projects/**/*.jsonl` | `%USERPROFILE%\.claude\projects\**\*.jsonl` | JSONL; `message.usage`: `input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`; model in `message.model`; date from `timestamp`. |
| **Codex** | `~/.codex/sessions/**/*.jsonl` | `%USERPROFILE%\.codex\sessions\**\*.jsonl` | JSONL; `payload.info.last_token_usage` or `payload.usage`: `input_tokens`, `output_tokens`, `cached_input_tokens`, `reasoning_output_tokens`; track model from `payload.model` / `model`. |
| **OpenCode** | `~/.local/share/opencode/opencode.db` | `%LOCALAPPDATA%\opencode\opencode.db` | SQLite (`message` table, `data` JSON where `role == "assistant"`): `tokens.input`, `tokens.output`, `tokens.reasoning`, `tokens.cache.read`, `tokens.cache.write`, `modelID`, `cost`, `time.created` (ms). |
| **Antigravity** | `~/.gemini/antigravity/` | `%USERPROFILE%\.gemini\antigravity\` | `conversation_summaries.db` tracks conversations/steps; mark as `detected` if no explicit token column is present. |
| **DeepSeek Harness** | `~/Library/Application Support/DeepSeek Harness`, `~/.deepseek` | `%APPDATA%\DeepSeek Harness`, `%USERPROFILE%\.deepseek` | Inspect local logs/DB if present; otherwise mark as `detected`. |
| **Workbuddy** | `~/.workbuddy` | `%USERPROFILE%\.workbuddy` | Inspect local logs/JSON if present. |
| **Grok Build** | `~/.grok`, `~/.grok-build` | `%USERPROFILE%\.grok` | Inspect local logs/JSON if present. |
| **Cline / Pi** | `~/.cline`, `~/.pi` | `%USERPROFILE%\.cline`, `%USERPROFILE%\.pi` | Inspect local logs/JSON if present. |

## Handoff Prompt Template (for the Next Computer)

Copy `ai_annual_report.json` to the next machine and tell your AI agent:

> 使用 `ai-annual-report` Skill，读取当前目录的 `ai_annual_report.json` 做 handoff 接续。请扫描这台电脑的本地 Harness（使用新的 `--device-id` 名称），幂等合并到同一个 JSON 文件，并重新生成 B 站风格的 `annual_ai_report.html`。
