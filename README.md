<div align="center">

# 🧧 AI Annual Report Skill · 你的年度 AI 报告

**把一句话提示词发给任意 AI 编程助手，自动汇总全机 Harness 用量、核对最新官方 API 单价，生成「宣纸 · 宫墙红」液态玻璃年度 AI 报告与高清分享海报。**

[![GitHub Stars](https://img.shields.io/github/stars/luyii-code-1/ai-annual-report-skill?style=for-the-badge&color=AA2116&labelColor=1F2124)](https://github.com/luyii-code-1/ai-annual-report-skill/stargazers)
[![Discussions Showcase](https://img.shields.io/github/discussions/luyii-code-1/ai-annual-report-skill?style=for-the-badge&color=425066&labelColor=1F2124&label=晒图区%20Discussions)](https://github.com/luyii-code-1/ai-annual-report-skill/discussions/1)
[![License](https://img.shields.io/badge/License-MIT-5F7A70?style=for-the-badge&labelColor=1F2124)](./LICENSE)
[![Zero Dependency](https://img.shields.io/badge/Zero_Deps-Pure_Offline_HTML-B8863B?style=for-the-badge&labelColor=1F2124)](#-核心特性)

[![Claude Code](https://img.shields.io/badge/Claude_Code-Supported-AA2116?style=flat-square)](./references/harnesses.md)
[![Codex](https://img.shields.io/badge/OpenAI_Codex-Supported-1F2124?style=flat-square)](./references/harnesses.md)
[![Antigravity](https://img.shields.io/badge/Antigravity-Supported-425066?style=flat-square)](./references/harnesses.md)
[![OpenCode](https://img.shields.io/badge/OpenCode-Supported-5F7A70?style=flat-square)](./references/harnesses.md)
[![DeepSeek](https://img.shields.io/badge/DeepSeek_Harness-Supported-9D2933?style=flat-square)](./references/harnesses.md)
[![Multi-Machine Handoff](https://img.shields.io/badge/多机续接-幂等合并-B8863B?style=flat-square)](#-多机续接提示词)

[🚀 直接复制提示词给 AI](#-最快用法把这段提示词直接发给你的-ai) · [✨ 核心特性](#-核心特性) · [🔄 多机续接](#-多机续接提示词) · [🖼️ 去 Discussions 晒出你的报告](https://github.com/luyii-code-1/ai-annual-report-skill/discussions/1)

</div>

---

## 🚀 最快用法：把这段提示词直接发给你的 AI

无需手动配环境、无需自己敲命令——打开你常用的 AI 编程助手（**Claude Code / Codex / OpenCode / Antigravity / Cursor / DeepSeek Harness**），**直接粘贴下面这段提示词**即可：

```text
请读取公开 Skill 仓库 https://github.com/luyii-code-1/ai-annual-report-skill 中的 SKILL.md 与模板文件，按规范完成我的年度 AI 报告：
1. 自动发现并扫描我这台电脑上所有 AI 编程 Harness（Claude Code、Codex、OpenCode、Antigravity、DeepSeek Harness、Cline/Pi 等，如存在 cc-switch 数据库也一并去重读取），仅聚合日期/工具/模型/Token 数值，绝不读取或保存对话正文与 API Key；
2. 生成报告前，先通过 OpenRouter API（https://openrouter.ai/api/v1/models）或各厂商官方价目表核对最新模型单价（覆盖 OpenAI、Anthropic、Google Gemini、DeepSeek、Kimi、GLM、MiniMax、Qwen 等），确保新模型费用折算准确；
3. 按 `{device_id}|{YYYY-MM-DD}|{harness}|{model}` 幂等写入 `ai_annual_report.json`，并基于仓库模板渲染单文件中文年度报告 `annual_ai_report.html`（含年度最常用模型提供厂商、全年模型演进轨迹、一屏自适应 5 级分位日历热力图、API 费用与缓存节省账单、1200×1600 高清分享海报导出）；
4. 完成后告诉我本地 `annual_ai_report.html` 与 `ai_annual_report.json` 的精确路径。
```

> [!TIP]
> **没有联网环境也能跑**：模板已内置 2026 主流模型官方参考单价，离线也能直接生成完整网页，打开页面后可随时点击「从 OpenRouter API 同步最新价格」或手动微调任意模型单价。

---

## 🔄 多机续接提示词（Mac + Windows / 公司 + 家里）

如果你有多台电脑（例如一台 MacBook + 一台 Windows 工作站）：
1. 在第一台电脑生成的 `annual_ai_report.html` 最后一页点击 **`一键复制（指令 + JSON 报表）`**；
2. 切到第二台电脑，**直接把剪贴板粘贴给那台电脑的 AI**，它会自动用新的 `device_id` 扫描本机并与已有 JSON **幂等合并（任意顺序、重复跑零重复累加）**，产出汇总后的完整年度报告。

或者直接附带第一台电脑的 `ai_annual_report.json` 文件，发送下面这段续接提示词：

```text
请读取 https://github.com/luyii-code-1/ai-annual-report-skill 的 SKILL.md，先载入我随附的 ai_annual_report.json（保留里面所有其他设备的数据），再用新的 device_id 扫描我当前这台电脑的所有 AI Harness，联网核对最新模型单价后幂等合并，重新生成 ai_annual_report.json 和 annual_ai_report.html。
```

---

## ✨ 核心特性

| 模块 | 亮点说明 |
| :--- | :--- |
| **🎨 宣纸 · 宫墙红液态玻璃美学** | 源自中国传统色系（宣纸 `#F9F4EE`、松烟墨 `#1F2124`、宫墙红 `#AA2116`、黛蓝 `#425066`、苔青 `#5F7A70`、洒金 `#B8863B`），支持「宣纸 / 墨夜」一键切换与极简 Fluent SVG 分页导航 |
| **🏛️ 年度最常用模型提供厂商** | 自动归类 OpenAI / Anthropic / Google Gemini / DeepSeek / Moonshot Kimi / 智谱 GLM / MiniMax / 通义 Qwen / 小米 MiMo 等厂商，高亮年度 Top 1 厂商占比与代表模型 |
| **🧭 全年模型演进轨迹** | 按时间轴自动还原一年里主力模型的更迭节点（例如 `GPT-5.2-Codex → Claude Sonnet → DeepSeek-V4-Flash → Gemini 4 → GPT-6.3-Astra`） |
| **💰 官方 API 费用 & 缓存节省账单** | 内置 2026 官方单价 + OpenRouter 实时同步 + 人民币 ¥ / 美元 $ 汇率切换 + DeepSeek 峰时/错峰切换 + Codex 缓存输入去重 + 自定义单价本地持久化 |
| **🗓️ 自适应 5 级分位日历热力图** | 采用活跃日真实分位数着色（避免单日极端峰值导致全图同色），CSS Grid 一屏自适应全年 53 周，**零横向滚动条** |
| **🧧 1200×1600 高清分享海报** | 一键导出宣纸纹理 + 金石 `年度印记` 印章 + 迷你柱状图 + 走势折线 + 2×2 核心指标的高清 PNG 海报 |
| **🔒 纯本地隐私聚合** | 仅采集数值型聚合统计，**绝不收集**提示词、代码片段、对话正文、API Key 或本地工作区路径 |

---

## 🖼️ 晒图交流 · Discussions

生成你的年度报告后，欢迎点击右上角 **「保存分享海报（高清 PNG）」**，到 [**Discussions 晒图区**](https://github.com/luyii-code-1/ai-annual-report-skill/discussions/1) 贴出你的年度总量、最常用模型厂商和海报图片！

---

## 📂 仓库结构（供 AI Skill 读取）

```text
ai-annual-report-skill/
├── SKILL.md                       # AI Agent 完整工作流、定价核对与视觉规范
├── templates/
│   └── annual_ai_report.html      # 100% 自包含单文件液态玻璃年度报告模板
├── scripts/
│   ├── scan_local.py              # 供 AI 调用的零依赖本地 Harness 扫描工具（支持 cc-switch / .zst）
│   └── generate_report.py         # 供 AI 调用的多机幂等合并与 HTML 渲染工具
├── references/
│   ├── schema.md                  # JSON 数据结构与幂等分桶协议
│   └── harnesses.md               # macOS / Windows / Linux 各 Harness 日志路径参考
├── examples/
│   └── sample_report.json         # 脱敏示例数据
└── README.md
```

<details>
<summary>进阶参考：本地直接预览示例数据（开发者调试用）</summary>

```bash
python3 scripts/generate_report.py examples/sample_report.json --html-out demo_annual_report.html
```

</details>
