# AI Annual Report Skill

An agent skill that guides any AI coding assistant to:

1. **Scan local AI Harnesses** (`Claude Code`, `Codex`, `OpenCode`, `Antigravity`, `DeepSeek Harness`, `Workbuddy`, `Grok Build`, `Cline / Pi`, etc.) for aggregated token usage.
2. **Maintain an idempotent multi-machine JSON report** (`ai_annual_report.json`) keyed by `{device_id}|{YYYY-MM-DD}|{harness}|{model}` with **handoff continuation** support.
3. **Generate a Bilibili-style animated Annual AI Report** (`annual_ai_report.html`) — a self-contained single-file HTML story with Chinese units (`亿` / `万`), vertical scroll-snap slides, per-slide neon themes, optional ambient danmaku, animated SVG donut & monthly trend chart, weekly calendar heatmap, 3D-tilt persona card with PNG poster export, and bidirectional multi-machine JSON import/export (plus standalone HTML export).

## Structure

```text
ai-annual-report-skill/
├── SKILL.md
├── references/
│   ├── schema.md      # JSON report schema & idempotent merge rules
│   └── harnesses.md   # Cross-platform paths & parsing hints
├── README.md
└── .gitignore
```

## Usage

Copy or point your AI agent to `SKILL.md`:

- **First scan**: Ask your AI to follow `SKILL.md` to scan this computer and generate `ai_annual_report.json` + `annual_ai_report.html`.
- **Handoff to another computer**: Copy `ai_annual_report.json` to the next machine and ask your AI to read it, scan the new machine with a distinct `device_id`, merge idempotently, and re-render `annual_ai_report.html`.

## Privacy

Only aggregated numeric stats (date, device ID, harness, model, token counts, cost estimate) are stored. No prompts, message bodies, API keys, or local project paths are saved.
