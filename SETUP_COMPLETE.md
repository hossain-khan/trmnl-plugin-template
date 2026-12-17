# TRMNL Plugin Template - Setup Complete

This template is configured for **[TRMNL Framework 3.4](https://trmnl.com/framework/docs/3.4)** (`v3.4.7`), **[`trmnlp`](https://github.com/usetrmnl/trmnlp)** (`v0.35+`) local development & headless browser testing, **[`trmnl-agent-skills`](https://github.com/usetrmnl/trmnl-agent-skills)**, and the latest [TRMNL Private Plugins](https://help.trmnl.com/en/articles/9510536-private-plugins) & [Recipe Best Practices](https://help.trmnl.com/en/articles/11395668-recipe-best-practices) specifications.

## What's Included

### Project Structure
```text
trmnl-plugin-template/
├── .claude/
│   ├── settings.json                 ← Auto-enables trmnl@trmnl-agent-skills in Claude Code
│   └── skills/trmnl/                 ← Bundled usetrmnl/trmnl-agent-skills (SKILL.md + references/)
├── .github/
│   ├── instructions/
│   │   └── trmnl.instructions.md     ← GitHub Copilot TRMNL skill instructions
│   └── workflows/
│       └── trmnl.yml                 ← GitHub Actions CI (`trmnlp lint`, `trmnlp test`, optional `push`)
├── .editorconfig                     ← Consistent coding styles
├── .gitignore                        ← Git ignore patterns (ignores _build/ and report/)
├── .trmnlp.yml                       ← Local preview configuration & mock variables
├── assets/
│   └── demo/
│       ├── preview-full.png          ← Rendered 1-bit OG full view screenshot (800×480)
│       ├── preview-half-horizontal.png
│       ├── preview-half-vertical.png
│       ├── preview-quadrant.png
│       └── sample-data.json          ← Test merge variables
├── bin/
│   └── trmnlp                        ← Official self-updating CLI wrapper (local gem or trmnl/trmnlp Docker image)
├── src/
│   ├── settings.yml                  ← Official TRMNL plugin settings, framework_version & custom_fields
│   ├── shared.liquid                 ← Shared variables, inline SVG icon, reusable partials
│   ├── full.liquid                   ← Full-screen layout (800×480 OG / 1040×780 X)
│   ├── half_horizontal.liquid        ← Top/bottom banner layout (800×240)
│   ├── half_vertical.liquid          ← Left/right column layout (400×480)
│   ├── quadrant.liquid               ← Quarter-size postcard layout (400×240)
│   ├── transform.js.example          ← Optional JavaScript serverless transform template (Node 24)
│   └── transform.py.example          ← Optional Python serverless transform template
├── tests/
│   └── plugin_spec.rb                ← Headless browser RSpec tests (`it_behaves_like 'a publishable recipe'`)
├── AGENTS.md                         ← Autonomous AI agent workflow guide
├── custom-fields.yml                 ← TRMNL Form Builder YAML reference & recipe linter examples
├── package.json                      ← Project metadata & convenience scripts
├── CONTRIBUTING.md                   ← Contribution guide
├── GETTING_STARTED.md                ← Step-by-step developer guide
├── README.md                         ← Complete documentation
└── LICENSE                           ← MIT License
```

## Key Features

- **Autonomous Local Dev, Linting & Headless Testing (`bin/trmnlp`)**:
  - `./bin/trmnlp serve` — Live preview server at `http://localhost:4567` with device, palette, dark mode, Text Scale, and Scale pickers
  - `./bin/trmnlp lint` / `./bin/trmnlp lint --format json` — All 36 official static validation checks across `src/settings.yml`, `src/*.liquid`, and `src/transform.*`
  - `./bin/trmnlp test --report report` — Headless Firefox (Selenium WebDriver) RSpec suite across TRMNL OG (`800×480` 1-bit & 2-bit) and TRMNL X (`1872×1404` 4-bit), portrait orientation, dark mode, `have_no_cut_text`, `have_ink`, `have_no_overflow`, `text_scale: 'large'`, boolean option toggles, and API error states, outputting `report/index.html`, `report/report.json`, and `report/og-vs-x*.png`
  - `./bin/trmnlp build --png` — Static HTML and palette-accurate PNG screenshot builder
- **Bundled `usetrmnl/trmnl-agent-skills`**:
  - Pre-configured for Claude Code (`.claude/settings.json` + `.claude/skills/trmnl/`), GitHub Copilot (`.github/instructions/trmnl.instructions.md`), OpenAI Codex, Gemini CLI, Cursor, OpenCode, and Antigravity (`AGENTS.md`)
- **TRMNL Framework 3.4 Compliant**:
  - Zero `<style>` blocks and zero emojis (ePaper safe)
  - Full `md:` / `lg:` responsive sizing for balanced visual parity across TRMNL OG and TRMNL X
  - 14-step grayscale (`gray-10`–`gray-75`), chromatic palette, and contrast-aware semantic badges (`label--primary`, `label--success`, `label--warning`, `label--error`)
  - Official `.progress-bar` component (`.content` + `.track > .fill`), `.item` pattern with required `.meta` and `.content`, and adaptive monochrome SVG icon (`image--adaptive`) in `.title_bar`

## Version History

- **v1.4.0** (December 2026) — Added persistent AI Layout Render Audit & Reporting system (`docs/layout-audit/`, `scripts/generate-layout-audit-report.py`, `scripts/generate-contact-sheets.py`), invocable `/trmnl-layout-audit` agent skill (`.claude/skills/trmnl-layout-audit/SKILL.md`), TRMNL Frame (`2560×1440 color-6a`) test coverage + `TRMNLCharts` column chart, and resolved all 8 baseline layout findings for 160/160 passing renderings
- **v1.3.0** (November 2026) — Modernized for `trmnlp` v0.35.0 & Framework 3.4.7: synced official `bin/trmnlp` (`run_in_docker`) and CI workflow (clean Xvfb/WebGL entrypoint + optional `push` job), switched `framework_version` to `latest`, fixed `.progress-bar` partial and `show_details` boolean resolution, fixed `select` option YAML mappings in `custom-fields.yml`, upgraded TRMNL X `lg:` scaling & divider spacing across all 4 views, expanded RSpec tests (`have_no_overflow` on all views + `text_scale: 'large'` + `show_details: 'false'`), and refreshed docs & preview screenshots
- **v1.2.0** (October 2026) — Incorporated `usetrmnl/trmnlp` (`src/` layout, `bin/trmnlp`, `.trmnlp.yml`, `tests/plugin_spec.rb`, `.github/workflows/trmnl.yml`), integrated `usetrmnl/trmnl-agent-skills` (`.claude/skills/trmnl/`, `.claude/settings.json`, `.github/instructions/trmnl.instructions.md`, `AGENTS.md`), and regenerated all 4 demo screenshots
- **v1.1.0** (October 2026) — Migrated to TRMNL Framework 3.4, updated `settings.yml` & `custom-fields.yml` to official TRMNL Form Builder and Private Plugins specifications, added Advanced Liquid patterns
- **v1.0.0** (January 2026) — Initial template release
