---
name: ai-annual-report
description: Guide an AI agent to scan local AI Harness token usage (Claude Code, Codex, OpenCode, Antigravity, DeepSeek Harness, Workbuddy, Grok Build, Cline/Pi), maintain an idempotent multi-machine JSON report with handoff continuation, and generate a Bilibili-style animated self-contained HTML Annual AI Report in Chinese units.
---

# AI Annual Report Skill

Use this skill when the user wants to:
1. Scan local AI coding Harnesses for token usage.
2. Produce or update a portable JSON report that can be copied to another computer for **handoff continuation** (multi-machine idempotent merging).
3. Render a **Bilibili-style animated Annual AI Report** (single-file self-contained HTML, Chinese units, bidirectional import/export).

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
Build a **single-file, self-contained HTML** (100% inline CSS + JS + SVG/Canvas, zero external CDN dependencies) inspired by the Bilibili Annual Report experience:

- **Chinese Units & Copy**:
  - Format all large numbers with Chinese units: `亿` (`>= 10^8`) and `万` (`>= 10^4`), raw locale integers below `10^4`. Avoid English magnitude abbreviations (`B`, `M`, `K`, `billion`, `million`).
  - Format dates in Chinese (`YYYY年M月D日`, `M月`), currency as `美元` (shown only when recorded cost > 0), and UI labels in natural Chinese.
- **Visual System & Motion**:
  - Full-screen vertical `scroll-snap-type: y mandatory` story slides with smooth per-slide accent theme transitions (`#00AEEC`, `#FB7299`, `#A78BFA`, `#2DD4BF`, `#FBBF24`), ambient particle `<canvas>`, subtle dot-grid overlay, and frosted glass cards.
  - Optional floating danmaku ambient layer with a top-bar toggle (`弹幕`).
  - Minimal top HUD (chapter label, danmaku toggle, import/export jump button, prev/next buttons, top gradient progress line) + right-side capsule navigation pills + keyboard navigation (`↑`/`↓`/`Space`/`Home`/`End`).
  - Scroll-triggered staggered entrance choreography (`.is-active` + `.reveal`), ease-out count-up animation for headline counters, SVG stroke draw-in for rings/trends, animated race bars with sheen sweep, calendar cell pop-in, and `prefers-reduced-motion` support.
- **Embed Report Data Cleanly**:
  - Store the embedded JSON in `<script id="report-data" type="application/json">...</script>` (escaping `</` as `<\/`) so the page can cleanly export an updated standalone HTML snapshot after merging additional machines in the browser.
- **Recommended 8-Slide Story Sequence**:
  1. **开篇封面**: Year display, date span, device/day/harness/model/message pills, CTA button.
  2. **年度总账**: Count-up grand total (`亿` / `万` Token), exact integer line, 2×2 KPI cards, interactive **SVG 环形构成图** (缓存读取 / 输入 / 输出 / 缓存写入 / 深度思考).
  3. **最佳拍档**: Champion Harness spotlight card + comparative animated share bars + detected-only directory tags.
  4. **灵魂模型**: Top 10 models with metallic rank badges (`冠/亚/季`) and metric toggle (`总量` / `输出` / `缓存`).
  5. **高光时刻**: Peak day, longest consecutive streak, active days, plus interactive **SVG 月度走势柱线面积复合图** with hover tooltips.
  6. **热力足迹**: 7-row (一～日) weekly calendar heatmap with `活跃区间` / `完整年度` toggle, month labels, legend (`少 → 多`), and day tooltip (date, Chinese total, message count, top tool/model).
  7. **年度称号**: Mouse-tracking 3D-tilt holographic persona card, dynamic achievement badges, and one-click **PNG 分享海报生成与下载** via Canvas.
  8. **多机续接 (双向导入 & 导出)**:
     - **导入**: Drag-and-drop or multi-select `.json` files to merge idempotently with toast feedback.
     - **导出**: One-click download merged `ai_annual_report.json`, one-click download merged standalone `annual_ai_report.html`, and one-click copy handoff prompt.
     - **状态面板**: Device list (with contribution bars and single-device remove button) + `handoff.history` timeline.

### Step 5: Verify & Hand Off
1. Confirm `ai_annual_report.json` is valid JSON and re-check total token sum matches bucket sum.
2. Confirm `annual_ai_report.html` opens standalone offline and has valid embedded JSON + zero syntax errors in inline JS.
3. Provide the exact paths of both files and the copyable handoff prompt for the next computer.
