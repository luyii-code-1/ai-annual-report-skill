---
name: ai-annual-report
description: Guide an AI agent to scan local AI Harness token usage (Claude Code, Codex, OpenCode, Antigravity, DeepSeek Harness, Workbuddy, Grok Build, Cline/Pi), maintain an idempotent multi-machine JSON report with handoff continuation, and generate a Liquid Glass Bilibili-style animated HTML Annual AI Report in Chinese units.
---

# AI Annual Report Skill

Public repository: `https://github.com/luyii-code-1/ai-annual-report-skill`

Use this skill when the user wants to:
1. Scan local AI coding Harnesses for token usage.
2. Produce or update a portable JSON report that can be copied (as a file or bundled inside a handoff prompt) to another computer for **handoff continuation**.
3. Render a **Liquid Glass × Bilibili-style animated Annual AI Report** (`annual_ai_report.html`, single-file self-contained HTML, Chinese units, bidirectional import/export).

## Bundled Scripts & Template

- `scripts/scan_local.py`: Zero-dependency Python 3 scanner that writes `ai_annual_report.json` (and optionally `annual_ai_report.html`).
- `scripts/generate_report.py`: Merges one or more `ai_annual_report.json` files idempotently and renders `templates/annual_ai_report.html`.
- `templates/annual_ai_report.html`: Standalone Liquid Glass × Bilibili-style report template (100% inline CSS/JS/SVG/Canvas, zero external CDNs).
- `examples/sample_report.json`: Sanitized sample data for testing.

## Workflow

### Step 1: Check for Handoff Input
Check whether the user provided an existing `ai_annual_report.json` file or pasted a fenced ```` ```json ... ``` ```` block from a previous machine's handoff prompt.
- If **yes**: save/read it first and preserve all existing `devices` and `buckets` from other `device_id`s.
- If **no**: initialize a new report following `references/schema.md`.

### Step 2: Discover & Scan Local Harnesses
Run `scripts/scan_local.py --out ai_annual_report.json --device-id <unique-name>` (or pass `--from-cc-switch` to read `~/.cc-switch/cc-switch.db` directly when available, respecting `input_token_semantics`).
- Deduplicates Claude Code streaming/copied lines by `message.id` and Codex `token_usage_record` by `response_id` (also supports `.jsonl.zst` when `zstandard` or `zstd` CLI is installed).
- Probe only directories that exist; never invent paths or guess missing token counts.
- Collect **only aggregated numeric stats** (no prompts, message bodies, API keys, or local workspace paths).

### Step 3: Aggregate Idempotently & Update Handoff State
Bucket every record by `{device_id}|{YYYY-MM-DD}|{harness}|{model}`:
- Replace **only** buckets matching the current `device_id`.
- Preserve all other devices' buckets untouched.
- Update `devices[device_id]` and append an entry to `handoff.history`.

### Step 3.5: Fetch Latest Model Pricing Before Generating Report
Before generating the final HTML report, fetch current API model pricing (for example from OpenRouter `https://openrouter.ai/api/v1/models` or official vendor pricing pages for OpenAI, Anthropic, Google Gemini, DeepSeek, Moonshot Kimi, Zhipu GLM, MiniMax, Qwen, and Xiaomi MiMo) so newly released models in the user's buckets have accurate input / output / cache-read rates.

### Step 4: Generate Liquid Glass × Bilibili-Style Annual Report
Run:
```bash
python3 scripts/generate_report.py ai_annual_report.json --html-out annual_ai_report.html
```
Key qualities guaranteed by `templates/annual_ai_report.html`:
- **Chinese Units & Copy**: `亿` (`>= 10^8`) and `万` (`>= 10^4`), Chinese dates (`YYYY年M月D日`), currency in `美元` when recorded cost > 0.
- **Chinese Heritage Editorial Liquid Glass Palette** (`宣纸` light default / `墨夜` warm charcoal toggle):
  - Grounded in authentic Chinese traditional colors: warm rice-paper canvas (`#F9F4EE → #F5EFE6 → #F0EBE2`), sumi ink (`#1F2124`), palace wall red (`#AA2116`), rouge (`#9D2933`), indigo slate (`#425066`), sage (`#5F7A70`), and ochre gold (`#B8863B`).
  - Multi-layer frosted liquid glass (`backdrop-filter: blur(26px) saturate(145%)`), subtle specular inner rims, painterly low-saturation morphing background washes, mouse-tracking sheen, and warm paper dust canvas.
- **Navigation, Motion & Poster Export**:
  - Top HUD consolidates page stepping into a single compact pill stepper (Microsoft Fluent UI `chevron_up`/`chevron_down` SVGs + `01/09` tabular index + disabled boundary states), paired with `scroll-snap-type: y proximity` and scroll-lock-guarded programmatic navigation (`DECK.scrollTo`) so tall slides scroll freely and rapid clicks never skip or stall.
  - Vertical 9-slide deck, optional `弹幕` layer, staggered reveal animations, count-up hero numbers, interactive SVG donut chart, champion Harness spotlight, Top 10 models with minimal hairline tabular ordinal indices (`01`, `02`, `03`...) & `总量 / 输出 / 缓存 / 费用` toggle, **API 费用账单** slide (built-in 2026 official rates, `人民币 ¥ / 美元 $` toggle, editable FX rate, DeepSeek peak/off-peak switch, one-click live sync from OpenRouter public pricing API `https://openrouter.ai/api/v1/models`, inline custom rate overrides persisted in `localStorage`, and Codex cached-input deduplication), SVG monthly bar+line+area chart, 7-row weekly calendar heatmap (`活跃区间 / 完整年度`), 3D-tilt holographic persona card + **1200×1600 editorial PNG share poster** (paper fiber texture, corner ticks, carved 2×2 `年度印记` seal stamp, mini Harness bars, monthly sparkline, and 2×2 KPI grid).
- **Complete Bidirectional Handoff**:
  - **导入**: Drag-and-drop / multi-file `.json` import **plus** paste-to-merge drawer (automatically extracts fenced ```` ```json ```` blocks).
  - **导出 & 复制**: **`一键复制（指令 + JSON 报表）`** (copies repo URL + instruction + complete JSON payload together), `仅复制短指令`, `导出 JSON`, and `导出合并后网页` (refreshes `<script id="report-data">` cleanly).

### Step 5: Verify & Hand Off
1. Confirm `ai_annual_report.json` is valid JSON and bucket totals match.
2. Confirm `annual_ai_report.html` contains valid embedded JSON and clean inline JS.
3. Return the exact paths of both files so the user can open the HTML directly or paste/copy the handoff bundle to their next computer.
