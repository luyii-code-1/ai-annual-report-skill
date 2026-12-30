# AI Annual Report Skill

An open, zero-dependency Agent Skill that guides any AI coding assistant to:

1. **Scan local AI Harnesses** (`Claude Code`, `Codex`, `OpenCode`, `Antigravity`, `DeepSeek Harness`, `Workbuddy`, `Grok Build`, `Cline / Pi`, etc.) for aggregated token usage.
2. **Maintain an idempotent multi-machine JSON report** (`ai_annual_report.json`) keyed by `{device_id}|{YYYY-MM-DD}|{harness}|{model}` with **handoff continuation** support.
3. **Generate a Chinese-red editorial Liquid Glass Annual AI Report** (`annual_ai_report.html`) — a self-contained single-file HTML story in an authentic **宣纸 · 宫墙红** palette (`#F9F4EE` rice-paper canvas, `#AA2116` palace-wall red, `#425066` indigo slate, `#1F2124` sumi ink; with `墨夜` dark mode), featuring Chinese units (`亿` / `万`), a compact Fluent SVG page stepper (`01/09`), optional ambient danmaku, animated SVG donut, Top 10 models with minimal ordinal indices (`01`/`02`/`03`), **API model billing & cache-savings calculator** (built-in 2026 official rates + live OpenRouter API sync + `¥/$` toggle + inline editable overrides), monthly trend chart, weekly calendar heatmap, 3D-tilt persona card with a **1200×1600 editorial PNG share poster** (paper grain, carved `年度印记` seal stamp, mini bars & sparkline), and bidirectional handoff (import/paste + export JSON/HTML + one-click copy prompt **with embedded JSON report**).

## One-Command Quick Start

Clone and run on macOS / Linux / Windows (Python 3 stdlib only, no `pip install` needed):

```bash
git clone https://github.com/luyii-code-1/ai-annual-report-skill.git && python3 ai-annual-report-skill/scripts/scan_local.py --out ai_annual_report.json --html-out annual_ai_report.html
```

Or preview immediately with the included sample data:

```bash
python3 ai-annual-report-skill/scripts/generate_report.py ai-annual-report-skill/examples/sample_report.json --html-out demo_annual_report.html
```

Merge reports from multiple computers idempotently:

```bash
python3 ai-annual-report-skill/scripts/generate_report.py mac.json win.json --json-out ai_annual_report.json --html-out annual_ai_report.html
```

## One-Line Handoff Prompt (for AI Agents)

Or just paste this single line to your AI assistant on any machine:

> 请从公开仓库 https://github.com/luyii-code-1/ai-annual-report-skill 读取 `SKILL.md`，扫描本机所有 Harness（使用新的 `device_id`），如果有随附的 `ai_annual_report.json` 请幂等合并后重新生成中文单位的液态玻璃 B 站风格年度报告 `annual_ai_report.html`。

## Repository Layout

```text
ai-annual-report-skill/
├── SKILL.md                       # Complete agent workflow & visual spec
├── scripts/
│   ├── scan_local.py              # Zero-dependency local Harness scanner
│   └── generate_report.py         # Idempotent merger & HTML renderer
├── templates/
│   └── annual_ai_report.html      # Liquid Glass × Bilibili-style single-file template
├── references/
│   ├── schema.md                  # JSON schema & idempotent merge rules
│   └── harnesses.md               # Cross-platform Harness paths & parsing hints
├── examples/
│   └── sample_report.json         # Fictional sanitized sample report
├── README.md
└── .gitignore
```

## Privacy

Only aggregated numeric stats (date, device ID, harness, model, token counts, optional recorded cost) are written to `ai_annual_report.json`. Prompts, message bodies, API keys, and local project paths are never collected. Real generated reports are listed in `.gitignore`.
