# TRMNL Plugin Template

A complete, production-ready starter template for building custom Private Plugins and Recipes for [TRMNL](https://trmnl.com) ePaper devices — powered by **[TRMNL Framework 3.4](https://trmnl.com/framework/docs/3.4)** (latest `v3.4.7`), **[`trmnlp`](https://github.com/usetrmnl/trmnlp)** (`v0.35+`) local preview & headless browser testing, and **[`trmnl-agent-skills`](https://github.com/usetrmnl/trmnl-agent-skills)** for autonomous AI coding agents.

## 🚀 Quick Start

### Prerequisites

- **Docker** (recommended — zero Ruby setup needed via [`bin/trmnlp`](bin/trmnlp)) **or** Ruby 4.0+ (`gem install trmnl_preview`)
- Understanding of [TRMNL Framework 3.4](https://trmnl.com/framework/docs/3.4) and [Element Sizes](https://trmnl.com/framework/docs/3.4/element_sizes)
- Familiarity with [Liquid 101](https://help.trmnl.com/en/articles/10671186-liquid-101), [Advanced Liquid](https://help.trmnl.com/en/articles/10693981-advanced-liquid), and [TRMNL Custom Filters](https://help.trmnl.com/en/articles/10347358-custom-plugin-filters)
- TRMNL account with Developer Edition add-on or BYOD license (see [Private Plugins Guide](https://help.trmnl.com/en/articles/9510536-private-plugins))

### Getting Started

1. **Clone this repository**:
   ```bash
   git clone https://github.com/your-username/your-plugin-name.git
   cd your-plugin-name
   ```

2. **Start the local live-reload preview server**:
   ```bash
   ./bin/trmnlp serve
   # Open http://localhost:4567 to preview Full, Half Horizontal, Half Vertical, and Quadrant views
   # Supports device, palette, dark mode, Text Scale, and Scale pickers
   ```

3. **Customize the configuration and template files**:
   - Update [`src/settings.yml`](src/settings.yml) with your plugin strategy, polling URL, `framework_version`, and `custom_fields`
   - Reference [`custom-fields.yml`](custom-fields.yml) for all supported [Custom Form Builder](https://help.trmnl.com/en/articles/10513740-custom-plugin-form-builder) field types and recipe linter rules
   - Update [`.trmnlp.yml`](.trmnlp.yml) with local mock `custom_fields`, `variables`, `time_zone`, or `asset_overrides`
   - Edit the 5 Liquid templates in [`src/`](src/) (`full`, `half_horizontal`, `half_vertical`, `quadrant`, `shared`)

4. **Lint, Test, Audit, and Render Screenshots Locally**:
   ```bash
   ./bin/trmnlp lint                  # Run all 36 official TRMNL static lint checks
   ./bin/trmnlp test --report report  # Headless Firefox RSpec tests (OG & X, portrait, dark mode, data-variation scenarios)
   npm run layout:report              # Generate tests/LAYOUT_TESTS.md visual preview gallery & tests/images/
   npm run layout:sheets              # Optional: tile 4 views per device/orientation into _build/contact-sheets/
   npm run layout:audit               # Validate docs/layout-audit/layout-render-assessments.json & generate HTML audit report
   ./bin/trmnlp build --png           # Render static HTML + palette-accurate PNG screenshots into _build/
   npm run build:color                # Render 4-color BWRY (color-4bwry) PNG screenshots into _build/
   npm run build:frame                # Render TRMNL Frame (2560x1440, color-6a) PNG screenshots into _build/
   ```
   > **Cloned this template for a new plugin?** The repo ships with a starter baseline audit (`Devel TRMNL`) in [`docs/layout-audit/`](docs/layout-audit/) and a bundled **[`trmnl-layout-audit`](.claude/skills/trmnl-layout-audit/SKILL.md)** skill. After developing your plugin and updating [`tests/plugin_spec.rb`](tests/plugin_spec.rb), invoke `/trmnl-layout-audit` (or say *"run the layout audit"*) in your AI coding agent — or paste the prompt from [`docs/layout-audit/README.md`](docs/layout-audit/README.md#copy-paste-ai-reviewer-prompt) — to generate your plugin-specific audit report.

5. **Push to TRMNL** (optional):
   ```bash
   ./bin/trmnlp login                 # Authenticate with your TRMNL API key
   ./bin/trmnlp push                  # Upload src/ templates and settings.yml to TRMNL
   ```

## 📁 Project Structure

```text
your-plugin-name/
├── .claude/
│   ├── settings.json                     # Auto-enables trmnl@trmnl-agent-skills in Claude Code
│   └── skills/
│       ├── trmnl/                        # Bundled usetrmnl/trmnl-agent-skills (SKILL.md + verbatim refs)
│       └── trmnl-layout-audit/           # Invocable visual layout audit skill (SKILL.md)
├── .github/
│   ├── instructions/
│   │   └── trmnl.instructions.md         # GitHub Copilot TRMNL skill instructions
│   └── workflows/
│       └── trmnl.yml                     # CI workflow running `trmnlp lint`, `trmnlp test`, and optional `push`
├── assets/
│   └── demo/                             # Demo preview screenshots & sample-data.json
├── bin/
│   └── trmnlp                            # Official self-updating CLI wrapper (local gem or trmnl/trmnlp Docker image)
├── docs/
│   └── layout-audit/                     # Persistent visual audit JSON, generated HTML report & AI workflow README
├── scripts/
│   ├── generate-layout-tests-md.js       # Builds tests/LAYOUT_TESTS.md & tests/images/ from report/report.json
│   ├── generate-layout-audit-report.py   # Validates layout-render-assessments.json & builds static HTML report
│   └── generate-contact-sheets.py        # Optional helper to tile 4 views into _build/contact-sheets/
├── src/
│   ├── settings.yml                      # Official TRMNL plugin settings, framework_version & custom_fields
│   ├── shared.liquid                     # Shared variables, inline SVG logo, reusable `{% template %}` partials
│   ├── full.liquid                       # Full-screen layout (800×480 OG / 1040×780 X)
│   ├── half_horizontal.liquid            # Top or bottom half of a 1Tx1B mashup (800×240)
│   ├── half_vertical.liquid              # Left or right half of a 1Lx1R mashup (400×480)
│   ├── quadrant.liquid                   # Quarter-size 2×2 mashup layout (400×240)
│   ├── transform.js.example              # Optional JavaScript serverless transform template (Node 24)
│   └── transform.py.example              # Optional Python serverless transform template
├── tests/
│   └── plugin_spec.rb                    # RSpec headless browser tests (`it_behaves_like 'a publishable recipe'`)
├── .trmnlp.yml                           # Local preview configuration, env interpolation & mock variables
├── AGENTS.md                             # AI agent guide (Codex, Gemini, Cursor, Claude Code, OpenCode, Antigravity)
├── custom-fields.yml                     # Form Builder YAML reference & recipe linter examples
├── GETTING_STARTED.md                    # Step-by-step developer guide
├── CONTRIBUTING.md                       # Contribution guidelines
├── LICENSE                               # MIT License
└── README.md                             # This file
```

## 🤖 AI Agent Skills & Autonomous Local Workflow

This template comes pre-configured with **[`usetrmnl/trmnl-agent-skills`](https://github.com/usetrmnl/trmnl-agent-skills)** and **[`usetrmnl/trmnlp`](https://github.com/usetrmnl/trmnlp)** across all major AI coding assistants:

| AI Harness | Included Configuration |
|---|---|
| **Claude Code / OpenCode** | [`.claude/settings.json`](.claude/settings.json) + [`.claude/skills/trmnl/SKILL.md`](.claude/skills/trmnl/SKILL.md) |
| **GitHub Copilot** | [`AGENTS.md`](AGENTS.md) + [`.github/instructions/trmnl.instructions.md`](.github/instructions/trmnl.instructions.md) |
| **OpenAI Codex / Gemini / Cursor / Antigravity** | [`AGENTS.md`](AGENTS.md) + bundled references in [`.claude/skills/trmnl/references/`](.claude/skills/trmnl/references/) |

AI agents can autonomously write markup, run all 36 static lint checks, execute headless Firefox visual/layout checks across OG & TRMNL X (including `og-vs-x*.png` side-by-side scaling reports), and inspect rendered PNGs without needing physical hardware:

```bash
./bin/trmnlp lint --format json    # Structured JSON lint diagnostics for agents
./bin/trmnlp test --report report  # Headless browser checks across OG & X, portrait, dark mode, cut text, blank screens, API errors
./bin/trmnlp build --png           # Render HTML & PNG snapshots in _build/ (supports --width, --height, --palette)
```

## 🎨 Template Files & View Adaptation Strategy

| File | Viewport (OG) | Usable Height | Mashup Slot | Layout Strategy |
|------|---------------|---------------|-------------|-----------------|
| [`src/shared.liquid`](src/shared.liquid) | Shared | — | Runs before every view | Defines shared variables, localized timestamps, inline base64 SVG logo, and `{% template %}` partials |
| [`src/full.liquid`](src/full.liquid) | `800×480` | `~320px` | Full screen | **The Canvas**: Hero value + status badge + 3-column metric grid with `md:`/`lg:` TRMNL X scaling |
| [`src/half_horizontal.liquid`](src/half_horizontal.liquid) | `800×240` | `~144px` | Top/Bottom (`1Tx1B`) | **The Banner**: Wide and shallow — columnizes content horizontally via 12-col `grid` (`col--span-5` + `col--span-7`) |
| [`src/half_vertical.liquid`](src/half_vertical.liquid) | `400×480` | `~368px` | Left/Right (`1Lx1R`) | **The Column**: Narrow and tall — stacks sections vertically with `layout--col` |
| [`src/quadrant.liquid`](src/quadrant.liquid) | `400×240` | `~144px` | Quarter (`2×2` / `3×3`) | **The Postcard**: Displays the single most important metric cleanly |

### Layout Previews

| Full Layout | Half Horizontal |
|---|---|
| ![Full Layout Preview](assets/demo/preview-full.png) | ![Half Horizontal Preview](assets/demo/preview-half-horizontal.png) |
| **Half Vertical** | **Quadrant** |
| ![Half Vertical Preview](assets/demo/preview-half-vertical.png) | ![Quadrant Preview](assets/demo/preview-quadrant.png) |

## ⚙️ Configuration (`src/settings.yml` & `custom-fields.yml`)

### [`src/settings.yml`](src/settings.yml)

Follows the official [Importing & Exporting Private Plugins](https://help.trmnl.com/en/articles/10542599-importing-and-exporting-private-plugins) and [`trmnlp`](https://github.com/usetrmnl/trmnlp) specification:

```yaml
name: Example Plugin
description: Template plugin for TRMNL devices
framework_version: latest          # "latest" tracks newest Framework 3.4.x release, or pin e.g. "3.4.7"
strategy: static                   # static (out-of-the-box demo) | polling | webhook | plugin_merge | async_polling | none
refresh_interval: 15               # minutes: 15 | 30 | 60 | 180 | 360 | 720 | 1440
polling_url: "https://trmnl.com/custom_plugin_example_data.json" # used when strategy: polling
polling_verb: get                  # get | post
polling_headers: ""                # Name: Value or name=value (one per line; supports {{ field }} interpolation)
polling_body: ""                   # Optional JSON payload for POST requests
no_screen_padding: 'no'            # 'no' | 'yes' (removes bleed margin)
dark_mode: 'no'                    # 'no' | 'yes'
custom_fields:
  - keyname: about
    name: About This Plugin
    field_type: author_bio
    category: productivity,utilities
    description: A starter template plugin built on TRMNL Framework 3.4.
    github_url: https://github.com/hossain-khan/trmnl-plugin-template
    learn_more_url: https://help.trmnl.com/en/articles/9510536-private-plugins
```

### Data Strategies ([Docs](https://help.trmnl.com/en/articles/17434705-plugin-strategies))
- **`polling`**: TRMNL fetches 1 or more newline-separated URLs (JSON, XML, RSS, CSV, plain text). Single URL merges at root (`{{ value }}`); multiple URLs merge under `{{ IDX_0.field }}`, `{{ IDX_1.field }}`.
- **`webhook`**: Your service POSTs `{"merge_variables": {...}}` to TRMNL's webhook URL (max 5KB stored payload, or 10KB on TRMNL+; supports `merge_strategy: "deep_merge"` or `"stream"`). Published webhook recipes must declare a `copyable_webhook_url` custom field.
- **`plugin_merge`**: Combines data already fetched by other plugins on your TRMNL account (preview locally via `merged_plugins:` in `.trmnlp.yml`).
- **`static`**: Renders hardcoded JSON from `static_data`.
- **`async_polling`**: Server responds HTTP 202 immediately, then POSTs `{"merge_variables": {...}}` to `{{ callback_url }}` within 15 minutes.
- **`none`**: Uses only `trmnl.*` globals or client-side JavaScript.

### Custom Form Fields ([Docs](https://help.trmnl.com/en/articles/10513740-custom-plugin-form-builder))
Defined under `custom_fields:` in [`src/settings.yml`](src/settings.yml) (with extended examples in [`custom-fields.yml`](custom-fields.yml)):

```yaml
- keyname: show_details
  field_type: boolean
  name: Show Additional Details
  description: Display secondary metrics in the layout
  default: true
  optional: true

- keyname: custom_title
  field_type: string
  name: Custom Plugin Title
  description: Leave blank to use the plugin instance name
  placeholder: Example Plugin
  optional: true
```

- **In Liquid templates**: `{{ trmnl.plugin_settings.custom_fields_values.custom_title }}` (note the plural `custom_fields_values`)
- **In Polling URL / Headers / Body**: `https://api.example.com/data?key={{ api_key | url_encode }}`
- **Select label/value pairs**: Write as unquoted YAML mappings (`- Source A: source_a`), never as quoted strings (`- "Source A: source_a"`).

## ✨ TRMNL Framework 3.4 Highlights

- **Zero Custom CSS & Zero Emojis**: Templates strictly use Framework 3.4 classes (no `<style>` blocks, no emojis, and only the official `style="width: X%"` fill on `.progress-bar`).
- **14-Step Linear Grayscale & Chromatic Palette**:
  - Grayscale: `bg--gray-10` through `bg--gray-75` (in steps of 5), `text--gray-*` (pair small gray text with `1bit:text--black`), `label--gray`, and shade-step borders `border--h-10` through `border--h-75`.
  - Chromatic & Semantic Roles: 10 hues (`red`, `orange`, `yellow`, `lime`, `green`, `cyan`, `blue`, `violet`, `purple`, `pink`) and semantic classes (`label--primary`, `label--success`, `label--warning`, `label--error`) with contrast-aware panel text selection (v3.4.3–3.4.4) and automatic perceptual grayscale fallback on 1/2/4-bit displays.
- **Responsive Scaling & Title Bar Refinements (v3.4.1–3.4.7)**:
  - Explicit [Element Sizes](https://trmnl.com/framework/docs/3.4/element_sizes) grid with `md:`, `lg:`, and `portrait:` scaling (`lg:value--giga`, `lg:title--xlarge`, etc.) so layouts fill both TRMNL OG and TRMNL X cleanly.
  - Automatic title bar ellipsis truncation (v3.4.5–3.4.6), full 40px title bar height preservation (v3.4.2), improved `data-clamp` on scaled screens, and `data-overflow-counter` fixes (v3.4.7).
- **Theme-Ready & Adaptive Icons**:
  - Uses `image--adaptive` on monochrome SVG icons so they recolor automatically for Dark Mode and v3 Themes (`Black and Yellow`, `White and Red`, `Dark`).
  - Uses `inverse` (`<div class="item inverse">`) to invert cards/items cleanly across all devices and themes.
- **Adaptive Charts (`TRMNLCharts`), Maps (`TRMNLMaps`), and `TRMNLPaint`**:
  - Runtime helpers automatically style Highcharts and MapLibre GL JS vector maps using live screen tokens.

## 🔧 Advanced Liquid & Custom Filters

From [Advanced Liquid](https://help.trmnl.com/en/articles/10693981-advanced-liquid), [Custom Plugin Filters](https://help.trmnl.com/en/articles/10347358-custom-plugin-filters), and [`usetrmnl/trmnl-liquid`](https://github.com/usetrmnl/trmnl-liquid):

```liquid
<!-- Convert UTC timestamp to user's local timezone -->
{{ timestamp | date: "%s" | plus: trmnl.user.utc_offset | date: "%H:%M" }}

<!-- Localized "Updated" label using l_word and utc_offset -->
{{ 'updated' | l_word: trmnl.user.locale }} {{ "now" | date: "%s" | plus: trmnl.user.utc_offset | date: "%H:%M" }}

<!-- Localized date formatting -->
{{ '2026-11-30' | l_date: '%y %b', trmnl.user.locale }}

<!-- Built-in QR code generation (do not use external QR services) -->
{{ "https://trmnl.com" | qr_code: 4, "m" }}

<!-- Random numbers, array push & sampling -->
{% assign rand = "" | random_number: 1, 100 %}
{% assign items = items | push: "New item" %}
{{ "a,b,c" | split: "," | sample }}

<!-- Unique DOM IDs for Mashup-safe JS / Charts -->
{% assign chart_id = "chart-" | append_random %}

<!-- Serialize objects for JavaScript -->
<script>
  document.addEventListener("DOMContentLoaded", function() {
    const payload = {{ data_object | json }};
  });
</script>
```

## 📚 Official TRMNL Resources

- [TRMNL Framework 3.4 Docs](https://trmnl.com/framework/docs/3.4) & [Element Sizes](https://trmnl.com/framework/docs/3.4/element_sizes) — Complete design system reference
- [Private Plugins Guide](https://help.trmnl.com/en/articles/9510536-private-plugins) & [Recipe Best Practices](https://help.trmnl.com/en/articles/11395668-recipe-best-practices) — Building and publishing plugins
- [Plugin Strategies](https://help.trmnl.com/en/articles/17434705-plugin-strategies) — Polling, Webhook, Plugin Merge, Static, Async Polling
- [Custom Plugin Form Builder](https://help.trmnl.com/en/articles/10513740-custom-plugin-form-builder) — User-facing YAML configuration fields
- [Advanced Liquid](https://help.trmnl.com/en/articles/10693981-advanced-liquid) & [Custom Plugin Filters](https://help.trmnl.com/en/articles/10347358-custom-plugin-filters) — Timezones, localization, QR codes, JS mixing
- [Importing & Exporting Private Plugins](https://help.trmnl.com/en/articles/10542599-importing-and-exporting-private-plugins) — ZIP archive specification
- [GitHub Sync](https://help.trmnl.com/en/articles/15977899-github-sync) & [`trmnlp` Local Dev Server](https://github.com/usetrmnl/trmnlp) — Version control, local preview, `trmnlp lint`, and `trmnlp test` ([Testing Docs](https://github.com/usetrmnl/trmnlp/blob/main/docs/testing.md))
- [TRMNL CLI](https://help.trmnl.com/en/articles/17226209-trmnl-cli), [MCP Server](https://help.trmnl.com/en/articles/17432548-mcp-server), & [TRMNL Agent Skills](https://github.com/usetrmnl/trmnl-agent-skills) — Terminal management & AI agent references
- [TRMNL Server IPs](https://trmnl.com/api/ips) — IP whitelist for self-hosted polling endpoints

## 📄 License

This template is provided under the MIT License — see [LICENSE](LICENSE) for details.
