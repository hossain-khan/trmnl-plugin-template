# TRMNL Agent Skills & Autonomous Local Workflow

This repository integrates **[`usetrmnl/trmnl-agent-skills`](https://github.com/usetrmnl/trmnl-agent-skills)** and **[`usetrmnl/trmnlp`](https://github.com/usetrmnl/trmnlp)** (`v0.35+`) so AI coding agents (Claude Code, GitHub Copilot, OpenAI Codex, Gemini CLI, Cursor, OpenCode, Antigravity) can build, lint, render, screenshot, and test TRMNL plugins autonomously.

## 1. Read First — Official TRMNL Production References

**Always read these references before writing or modifying markup, proposing layout fixes, or auditing screenshots.** The bundled references in `.claude/skills/trmnl/references/` are **verbatim copies** of the prompts TRMNL's own production AI assistant and MCP server use:

| # | Reference | What it covers |
|---|---|---|
| 1 | [`.claude/skills/trmnl/SKILL.md`](.claude/skills/trmnl/SKILL.md) | Complete TRMNL skill overview, MCP server setup (`https://trmnl.com/mcp`), and tool name mapping |
| 2 | [`.claude/skills/trmnl/references/agent_prompt.md`](.claude/skills/trmnl/references/agent_prompt.md) | Core rules: data-first hard gate, mandatory workflows, view dimensions (`800×480`, `800×240`, `400×480`, `400×240`), layout system, image dithering, no-custom-styles, no-emojis, common mistakes |
| 3 | [`.claude/skills/trmnl/references/template_guide.md`](.claude/skills/trmnl/references/template_guide.md) | Complete TRMNL Framework 3.4 design system reference — every framework class, layout pattern, chart code, item component, and custom-fields YAML schema |
| 4 | [`.claude/skills/trmnl/references/framework_v3_guide.md`](.claude/skills/trmnl/references/framework_v3_guide.md) | Framework v3 supplement: chromatic palette (`text--red`, `bg--blue`, etc.), CSS variables, label variants, `TRMNLCharts`, `TRMNLMaps`, `image--adaptive`, and v3 migration patterns |
| 5 | [`.claude/skills/trmnl-layout-audit/SKILL.md`](.claude/skills/trmnl-layout-audit/SKILL.md) | Invocable `trmnl-layout-audit` skill — automates screenshot regeneration, contact sheets, visual inspection, JSON assessment updates, and HTML report generation |

## 2. Project Layout (`trmnlp` Standard)

```text
trmnl-plugin-template/
├── .trmnlp.yml                   # Local dev config, mock custom_fields & sample merge variables
├── bin/trmnlp                    # Official CLI wrapper (local `trmnl_preview` gem or `trmnl/trmnlp` Docker image)
├── src/
│   ├── settings.yml              # Plugin configuration, framework_version, polling/webhook settings & custom_fields
│   ├── shared.liquid             # Shared Liquid variables, inline SVG icon, and reusable `{% template %}` partials
│   ├── full.liquid               # Full screen view (800×480 OG / 1040×780 X)
│   ├── half_horizontal.liquid    # Half horizontal view (800×240)
│   ├── half_vertical.liquid      # Half vertical view (400×480)
│   ├── quadrant.liquid           # Quadrant view (400×240)
│   ├── transform.js.example      # Optional JavaScript serverless transform template
│   └── transform.py.example      # Optional Python serverless transform template
├── docs/
│   └── layout-audit/
│       ├── layout-render-assessments.json  # JSON source of truth for per-screenshot visual audit & findings
│       ├── layout-audit-report.html        # Generated self-contained HTML audit report (do not hand-edit)
│       └── README.md                       # Audit rubric, workflow, schema & copy-paste AI reviewer prompt
├── scripts/
│   ├── generate-layout-tests-md.js         # Builds tests/LAYOUT_TESTS.md & tests/images/ from report/report.json
│   ├── generate-layout-audit-report.py     # Validates layout-render-assessments.json & generates HTML report
│   └── generate-contact-sheets.py          # Optional Pillow helper to tile 4 views into _build/contact-sheets/
├── tests/
│   ├── plugin_spec.rb                      # RSpec headless browser tests (`it_behaves_like 'a publishable recipe'`)
│   ├── LAYOUT_TESTS.md                     # Generated visual screenshot gallery
│   └── images/                             # Rendered scenario PNGs covered by the layout audit
└── assets/
    ├── icon.svg                  # 512×512 marketplace icon source (SVG)
    ├── icon.png                  # 512×512 marketplace icon (PNG)
    └── demo/                     # Sample JSON payload and rendered preview screenshots
```

## 3. Autonomous Agent Verification Workflow (`./bin/trmnlp`)

Whenever you create or modify files in `src/` or `.trmnlp.yml`, **always** run the local verification loop before finishing:

### Step 1: Static Linter (`trmnlp lint`)
```bash
./bin/trmnlp lint --format json
```
Runs all 36 official TRMNL lint checks against `src/settings.yml`, custom field definitions, Liquid filters/syntax, Framework 3.4 classes/prefixes, and upload size limits (`<= 100 KB`). Fix all reported issues before proceeding.

### Step 2: Headless Browser & Publishable Recipe Tests (`trmnlp test`)
```bash
./bin/trmnlp test --report report
```
Renders all 4 layouts (`full`, `half_horizontal`, `half_vertical`, `quadrant`) in headless Firefox via Selenium WebDriver, runs `tests/plugin_spec.rb` (`it_behaves_like 'a publishable recipe'`, `have_no_overflow`, `have_no_problems`, `have_no_cut_text`, `have_ink`, dark mode, portrait, TRMNL OG & X, API failures, and boolean/select option screens), and writes:
- `report/index.html` and `report/report.json`
- `report/og-vs-x.png` and `report/og-vs-x-<view>.png` (side-by-side OG vs. TRMNL X scaling comparisons)
- `report/images/` (individual device/orientation renders, including `v2` portrait)

### Step 3: Build Screenshots & Visually Inspect (`trmnlp build --png`)
```bash
./bin/trmnlp build --png
```
Generates `_build/full.png`, `_build/half_horizontal.png`, `_build/half_vertical.png`, and `_build/quadrant.png` (plus `.html` files). You can also pass `--width`, `--height`, and `--palette <id>` (e.g. `color-4bwry`, `color-6a`, `gray-4`) to test specific devices and color panels. Open and inspect `_build/*.png`, `report/og-vs-x*.png`, and **`v2` portrait renders in `report/images/`** using your vision/file-reading tool before submitting to `trmy` to verify:
- Zero text clipping, overlap, `...` clamping truncation, or wasted vertical whitespace across all 4 view sizes, OG, TRMNL X landscape, and TRMNL X portrait
- Proper visual hierarchy, scaling (`md:` / `lg:` steps), and whitespace balance
- No missing images or broken icons (remember: **no emojis** and **no custom CSS/inline `style="..."` attributes**)

### Step 4: Persistent Visual Layout Audit (`docs/layout-audit/`)
Invoke the bundled **[`trmnl-layout-audit`](.claude/skills/trmnl-layout-audit/SKILL.md)** skill (e.g. `/trmnl-layout-audit` or *"run the layout audit"*), or run the persistent visual audit loop documented in [`docs/layout-audit/README.md`](docs/layout-audit/README.md):
```bash
npm run layout:report    # Refresh tests/images/ and tests/LAYOUT_TESTS.md
npm run layout:sheets    # Optional: tile 4 views per device/orientation into _build/contact-sheets/
npm run layout:audit     # Validate 100% coverage in layout-render-assessments.json & regenerate HTML report
```
- Visually inspect **every** rendering in `tests/images/` (via `_build/contact-sheets/*.png` or individual PNGs) — never mark renderings `pass` without looking.
- Record reusable findings in `docs/layout-audit/layout-render-assessments.json` with concrete Framework 3.4 + Liquid fixes verified against `.claude/skills/trmnl/references/`.
- **New plugin cloned from this template**: After implementing a new plugin's templates and `tests/plugin_spec.rb` scenarios, run the audit to **replace** the starter template's `Devel TRMNL` metadata, `variations`, `devices`/`views` (if changed), `findings`, and `renderings` with the new plugin's own visual audit — do not leave starter-template assessments behind.
- Re-run `npm run layout:audit` (exits non-zero if any PNG in `tests/images/` is unassessed or any status mismatches its `issue_ids`) and commit the JSON + generated HTML report together.

### Step 5: Pre-`trmy` & Marketplace Submission Checklist
- **Device-Prefix Rule (Critical for Frame)**: `sm:` targets Kindle; `md:` targets TRMNL OG **and** TRMNL Frame (`screen--frame` + `screen--md`); `lg:` targets TRMNL X (`screen--lg`). There is **no `frame:` or `xl:` CSS prefix** — branch in Liquid on `trmnl.device.model == 'frame'` or `trmnl.device.width` for Frame-specific scaling.
- **Horizontal Blowout Prevention**: Add `w--full w--max-full w--min-0` on flex/grid containers (`.item`, `.content`, `.flex`) and `data-fit-value="true"` spans so long unbreakable words or dense metrics never push past container bounds.
- **`data-fit-value` Height vs. Width**: `data-fit-value` / `data-value-fit-max-height` constrains height, not single-word width — step down initial `value--*` sizes in Liquid (e.g. based on string length) when long words or multi-digit values appear.
- **Portrait Breakpoint Cascade**: Stack multi-column grids across both OG and TRMNL X portrait using `portrait:grid--cols-1 md:portrait:grid--cols-1 lg:portrait:grid--cols-1`, use `md:portrait:*` / `lg:portrait:*` when overriding `md:*` / `lg:*`, and add `data-clamp` + responsive `value--*` sizes on secondary cards.
- **Data-Variation Matrix & Visual Gallery**: Keep `tests/plugin_spec.rb` testing empty, minimal, long-text/unbreakable-word, dense, and toggled-field scenarios across `og_png`, `og_bwry` (`color-4bwry`), `v2`, and `frame` (`2560×1440`, `color-6a`) (`landscape` + `portrait`, all 4 views) alongside `amazon_kindle_2024` baseline checks. Use `now:` when recording pixel snapshots (`match_snapshot`). After `./bin/trmnlp test --report report`, run `npm run layout:report` (`node scripts/generate-layout-tests-md.js`) to regenerate `tests/LAYOUT_TESTS.md` and `tests/images/` for PR visual diffs.
- **Framework 3.4 Components & Media**: Use `smart_list` (`.columns` with a single `.column` and `data-overflow-max-cols`), `dithered_image` (`image-dither` on content images; `image--adaptive` on 24×24 icons), `border--h-10`–`border--h-75`, `data-table-overflow-counter`, and `TRMNLCharts.watch()` + `TRMNLCharts.options()`/`series()` + `TRMNLPaint.px()` for charts (no hex colors or fixed pixel heights).
- **Marketplace Assets & Bio**: Ensure `512×512` `assets/icon.svg` + `assets/icon.png` are present, `author_bio.description` in `src/settings.yml` includes clear usage and scheduling/refresh tips, and `author_bio.category` uses only approved values from `https://trmnl.com/api/categories` (unapproved entries fail `trmnlp push` with HTTP 422).

## 4. Non-Negotiable TRMNL Framework 3.4 Rules

1. **NO Custom CSS or Inline Styles**: Never use `<style>` blocks or inline `style="..."` attributes (only exception: `style="width: X%"` on `.fill` inside `.progress-bar` — official Framework 3.4 Progress Bar API).
2. **NO Emojis**: Emojis render as blank tofu boxes on e-ink hardware. Use text labels, semantic badges (`label--primary`, `label--success`, `label--warning`, `label--error`), or monochromatic SVGs with `image--adaptive`.
3. **NO `<div class="view">` Wrapper in View Templates**: TRMNL's host layout provides `.screen` and `.view` automatically. Each view template (`src/full.liquid`, etc.) must start directly with `<div class="layout ...">`, followed by `<div class="title_bar">` as a sibling (never nested inside `.layout`).
4. **Valid Framework Classes & Prefixes**: Verify element sizes at [Element Sizes](https://trmnl.com/framework/docs/3.4/element_sizes) (`title`/`label` stop at `xxlarge`; `description` starts at `base`; no `medium` size; no negative spacing like `-mt--2`; add `1bit:text--black` to small gray text; use `lg:title--base`, not `lg:title`).
5. **Form Builder & Recipe Hygiene**: Use plural `trmnl.plugin_settings.custom_fields_values` (never `custom_field_values`), write select label/value pairs as unquoted YAML mappings (`- Label: value`), use `boolean` instead of Yes/No `select`, use `lat_lon` for coordinates, use built-in `qr_code` Liquid filter instead of external QR services, and include a non-Discord author contact in `author_bio`.
6. **Data-First & Graceful Empty States**: Always guard against missing/empty data and display a clean fallback card when unconfigured.
