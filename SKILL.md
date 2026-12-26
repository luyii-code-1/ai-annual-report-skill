---
name: ai-annual-report
description: Guide an AI agent to scan local AI Harness token usage (Claude Code, Codex, OpenCode, Antigravity, DeepSeek Harness, Workbuddy, Grok Build, Cline/Pi), maintain an idempotent multi-machine JSON report with handoff continuation, and generate a Bilibili-style self-contained HTML Annual AI Report.
---

# AI Annual Report Skill

Use this skill when the user wants to:
1. Scan local AI coding Harnesses for token usage.
2. Produce or update a portable JSON report that can be copied to another computer for **handoff continuation** (multi-machine idempotent merging).
3. Render a **Bilibili-style Annual AI Report** (single-file self-contained HTML).

## Workflow

### Step 1: Check for Handoff Input
Ask the user (or check the current directory) whether an existing `ai_annual_report.json` is being handed off from another machine.
- If **yes**: read it first and preserve all existing `devices` and `buckets` from other `device_id`s.
- If **no**: initialize a new report following `references/schema.md`.

### Step 2: Discover Local Harnesses
Scan only the directories that actually exist on the current machine. Do not invent paths or guess missing token counts.
See `references/harnesses.md` for known paths and parsing hints for:
- Claude Code (`~/.claude/projects/**/*.jsonl`)
- Codex (`~/.codex/sessions/**/*.jsonl`)
- OpenCode (`~/.local/share/opencode/opencode.db`)
- Antigravity (`~/.gemini/antigravity/`)
- DeepSeek Harness (`~/Library/Application Support/DeepSeek Harness` / `~/.deepseek`)
- Workbuddy, Grok Build, Cline / Pi (detect and parse if present; otherwise record as `not_found`)

Use lightweight shell commands or a quick one-off script to extract **only aggregated statistics** (no conversation text, prompts, or local file paths).

### Step 3: Aggregate Idempotently & Update Handoff State
Bucket every record by:
```
{device_id}|{YYYY-MM-DD}|{harness}|{model}
```
When writing `ai_annual_report.json`:
- Replace **only** buckets matching the current `device_id` (so re-running on the same machine never double-counts).
- Keep all other devices' buckets intact.
- Update `devices[device_id]` with `os`, `arch`, `last_scanned_at`, `harnesses_found`, and `notes`.
- Append a concise entry to `handoff.history` (`device_id`, `action`, `timestamp`, `buckets_updated`).
- Never store raw prompts, API keys, or local project paths inside the JSON.

### Step 4: Generate Bilibili-Style Annual AI Report (`annual_ai_report.html`)
Build a **single-file, self-contained HTML** (inline CSS + inline JS + embedded JSON) inspired by the Bilibili Annual Report experience:
- **Vertical story slides** (`scroll-snap-type: y mandatory`, each section ~`100vh`) with crisp progress dots on the right.
- **Visual language**: dark canvas with vivid neon/Bilibili-inspired accents (`#00AEEC`, `#FB7299`, `#A78BFA`, `#34D399`), bold display typography, subtle CSS transitions/reveal-on-scroll.
- **Recommended story sequence**:
  1. **封面 / Cover**: Year title (e.g. `2026 你的年度 AI 报告`), total devices, active days, total tokens headline.
  2. **年度总账 / Grand Total**: Big animated counter for total tokens, input vs. output vs. cache split, estimated cost / message count.
  3. **最佳拍档 / Favorite Harness**: #1 Harness share, bar comparison across all detected Harnesses.
  4. **灵魂模型 / Top Models**: Top 5–10 models ranked by tokens.
  5. **高光时刻 / Peak Day & Streak**: Highest single-day token burst, longest consecutive active streak, monthly rhythm chart.
  6. **热力足迹 / Activity Heatmap**: Compact annual grid colored by daily token intensity.
  7. **年度称号 / AI Persona Badge**: Deterministic playful title computed from stats (e.g., `亿级 Token 架构师`, `深夜编码星人`, `缓存省钱大师`, `多端协作达人`).
  8. **多机接续 & 分享页 / Handoff & Poster Card**: Summary card showing all merged `device_id`s, a copyable handoff instruction snippet, and a drag-and-drop JSON drop zone to merge another computer's report directly in the browser.

### Step 5: Verify & Hand Off
1. Confirm `ai_annual_report.json` is valid JSON and re-check total token sum matches bucket sum.
2. Confirm `annual_ai_report.html` opens standalone (no external CDN fetches required).
3. Tell the user the exact path of both files and give them the 2-line handoff prompt to paste on their next computer.
