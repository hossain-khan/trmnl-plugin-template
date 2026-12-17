# Getting Started with This Template

This guide walks you through setting up, previewing, testing, and deploying your TRMNL Private Plugin or Recipe using **[TRMNL Framework 3.4](https://trmnl.com/framework/docs/3.4)**, **[`trmnlp`](https://github.com/usetrmnl/trmnlp)** (`v0.35+`), and **[`trmnl-agent-skills`](https://github.com/usetrmnl/trmnl-agent-skills)**.

## Step 1: Clone the Repository

Clone this repository as a starting point for your plugin:

```bash
git clone https://github.com/your-username/your-plugin-name.git
cd your-plugin-name
```

## Step 2: Customize Configuration Files

### Update [`src/settings.yml`](src/settings.yml)

1. Choose your plugin's **strategy** ([Plugin Strategies Guide](https://help.trmnl.com/en/articles/17434705-plugin-strategies)):
   - `polling` — TRMNL fetches 1 or more newline-separated URLs (`polling_url`, `polling_verb`, `polling_headers`, `polling_body`)
   - `webhook` — Your service POSTs `{"merge_variables": {...}}` to TRMNL's webhook URL (max 5KB, 10KB on TRMNL+; include a `copyable_webhook_url` custom field for recipes)
   - `plugin_merge` — Combines data already fetched by other plugins on your account
   - `static` — Uses JSON defined in `static_data`
   - `async_polling` — Server responds HTTP 202 and POSTs to `{{ callback_url }}` within 15 minutes
   - `none` — Uses only `trmnl.*` globals or client-side JS

2. Configure your `polling_url`, `framework_version`, and `refresh_interval`:
   ```yaml
   name: My Cool Plugin
   description: Displays metrics from my service
   framework_version: latest
   strategy: polling
   refresh_interval: 15
   polling_url: "https://api.example.com/v1/stats"
   polling_verb: get
   polling_headers: "authorization=Bearer {{ api_key }}"
   no_screen_padding: 'no'
   dark_mode: 'no'
   ```

3. Configure your **Custom Form Fields** under `custom_fields:` in [`src/settings.yml`](src/settings.yml) (see [`custom-fields.yml`](custom-fields.yml) for the full field type list and examples):
   ```yaml
   custom_fields:
     - keyname: about
       name: About This Plugin
       field_type: author_bio
       category: productivity
       description: Displays live metrics on your TRMNL device.
       github_url: https://github.com/your-username/your-plugin

     - keyname: api_key
       field_type: password
       name: API Key
       description: Create a key in <a href="https://example.com/settings" class="underline">account settings</a>
       optional: false

     - keyname: units
       field_type: select
       name: Units
       options:
         - Metric: metric
         - Imperial: imperial
       default: metric
       optional: true
   ```
   > **Important Form Builder & Linter Rules (`trmnlp lint`)**:
   > - Required keys for every field: `keyname`, `field_type`, `name`
   > - Every custom field declared in `src/settings.yml` must be referenced in `polling_url`, `polling_headers`, `polling_body`, `src/*.liquid`, or `src/transform.*`
   > - Always access values via plural `trmnl.plugin_settings.custom_fields_values.<keyname>` (never `custom_field_values`)
   > - All fields are **required by default** unless `optional: true` is added
   > - Write `select` label/value pairs as unquoted YAML mappings (`- Metric: metric`), **not** quoted strings (`- "Metric: metric"`). Values are stored lowercase
   > - Use `boolean` instead of Yes/No `select` fields, `lat_lon` instead of separate lat/lon fields, and embed `https://` links in descriptions with `<a href="..." class="underline">`
   > - Include a reachable non-Discord contact (`email_address`, `github_url`, or `learn_more_url`) in `author_bio`

### Update [`.trmnlp.yml`](.trmnlp.yml)

Configure local mock values for `custom_fields` (supporting `{{ env.VARIABLE }}` interpolation for secrets), sample merge `variables`, optional `time_zone`, and optional `asset_overrides` so `./bin/trmnlp serve` and `./bin/trmnlp build` can render offline or override live polling data.

## Step 3: Edit Template Files ([`src/`](src/))

### Hard Rules for ePaper Templates
- **Never wrap markup in `<div class="view">`**: The TRMNL platform provides `<div class="screen"><div class="view view--*">` automatically. Start your template with `<div class="layout ...">`.
- **`<div class="layout">` and `<div class="title_bar">` must be siblings** (never nest `.title_bar` inside `.layout`).
- **No `<style>` blocks or inline `style="..."` attributes**: Use Framework 3.4 utility classes (`stretch`, `grid`, `col--span-*`, `flex`, `gap--*`). The only standard exception is `style="width: X%"` on `.fill` inside `.progress-bar`.
- **No emojis**: ePaper fonts do not include emojis (they render as empty boxes `□`). Use text labels, semantic badges (`label--success`, `label--warning`, `label--error`), or inline SVGs with `image--adaptive`.
- **Keep small gray text legible on 1-bit screens**: Pair `label--small text--gray-*` with `1bit:text--black` (or `1bit:text--white` on dark panels).
- **Use built-in `qr_code` filter**: Never load QR codes from external image URLs.

### 1. [`src/shared.liquid`](src/shared.liquid)
Runs before any view template. Define shared variables, inline 24×24 SVG icons, and reusable `{% template %}` blocks:

```liquid
{% template my_metric %}
<div class="item">
  <div class="meta"></div>
  <div class="content">
    <span class="value value--large lg:value--xlarge value--tnums" data-fit-value="true">{{ value }}</span>
    <span class="label lg:label--large">{{ label }}</span>
  </div>
</div>
{% endtemplate %}
```

Render partials in any view template by the template block's name:
```liquid
{% render "my_metric", value: 42, label: "Active Users" %}
```

### 2. Adapt Across All 4 View Sizes
- **[`src/full.liquid`](src/full.liquid) (`800×480` OG / `1040×780` X, ~320px content height)**: Full canvas — use 12-col `grid` with `col--span-*` or `grid--cols-3`, with `md:`/`lg:` steps for TRMNL X.
- **[`src/half_horizontal.liquid`](src/half_horizontal.liquid) (`800×240`, ~144px content height)**: Wide banner (top/bottom of `1Tx1B` mashup) — arrange blocks horizontally side-by-side (`layout--row`, `grid`).
- **[`src/half_vertical.liquid`](src/half_vertical.liquid) (`400×480`, ~368px content height)**: Narrow column (left/right of `1Lx1R` mashup) — stack content vertically (`layout--col`).
- **[`src/quadrant.liquid`](src/quadrant.liquid) (`400×240`, ~144px content height)**: Postcard (`2×2` mashup) — show only the single most important metric.

## Step 4: Preview, Lint, Test & Deploy with `bin/trmnlp`

The included [`bin/trmnlp`](bin/trmnlp) wrapper script automatically uses a locally installed `trmnl_preview` gem or runs the official `trmnl/trmnlp` Docker container (self-updating its launcher once a day):

```bash
# 1. Start live-reload local server at http://localhost:4567
./bin/trmnlp serve

# 2. Run all 36 official static lint checks (use --format json for AI agents)
./bin/trmnlp lint

# 3. Run RSpec headless browser tests across OG & X, portrait, dark mode, cut text, blank screens, and API errors
./bin/trmnlp test --report report

# 4. Build static HTML and palette-accurate PNG screenshots into _build/
./bin/trmnlp build --png
# Optional: render a specific device size or color palette
./bin/trmnlp build --png --width 1872 --height 1404 --palette color-6a

# 5. Authenticate and push directly to TRMNL (or zip the files inside src/ for manual Import)
./bin/trmnlp login
./bin/trmnlp push
```

## Step 5: Run the AI Visual Layout Audit for Your New Plugin

This template ships with a **starter baseline audit** (`Devel TRMNL`) in [`docs/layout-audit/`](docs/layout-audit/) and a ready-to-use **`trmnl-layout-audit`** agent skill at [`.claude/skills/trmnl-layout-audit/SKILL.md`](.claude/skills/trmnl-layout-audit/SKILL.md). Once you finish developing your own plugin and updating [`tests/plugin_spec.rb`](tests/plugin_spec.rb), invoke the audit with your AI coding agent (Claude Code, Codex, Copilot, Cursor, Gemini CLI, OpenCode, or Antigravity):

1. **Fastest way (Agent Skill):** Invoke `/trmnl-layout-audit` (or tell your agent *"run the trmnl-layout-audit skill"*). It automatically reads the Framework 3.4 references, runs `trmnlp lint` / `trmnlp test` / `layout:report` / `layout:sheets`, visually inspects every screenshot, replaces the starter `Devel TRMNL` baseline in `docs/layout-audit/layout-render-assessments.json`, and regenerates `docs/layout-audit/layout-audit-report.html`.
2. **Manual / Copy-Paste fallback:** If your agent does not auto-load `.claude/skills/`, copy the **Copy-Paste AI Reviewer Prompt** from [`docs/layout-audit/README.md`](docs/layout-audit/README.md#copy-paste-ai-reviewer-prompt) into your agent.
3. Review the generated [`docs/layout-audit/layout-audit-report.html`](docs/layout-audit/layout-audit-report.html) locally, fix any `broken` or `warning` findings, and re-run the skill before publishing.

## Useful Variables & Filters

### TRMNL Global Variables (`{{ trmnl }}`)
```liquid
<!-- User info & localization -->
{{ trmnl.user.first_name }}
{{ trmnl.user.locale }}
{{ trmnl.user.time_zone_iana }}
{{ trmnl.user.utc_offset }}

<!-- Plugin settings & custom fields -->
{{ trmnl.plugin_settings.instance_name }}
{{ trmnl.plugin_settings.strategy }}
{{ trmnl.plugin_settings.data_fetched_utc }}
{{ trmnl.plugin_settings.refresh_interval_minutes }}
{{ trmnl.plugin_settings.custom_fields_values.custom_title }}

<!-- Device & system info -->
{{ trmnl.device.model }}
{{ trmnl.device.bit_depth }}
{{ trmnl.device.width }}
{{ trmnl.device.height }}
{{ trmnl.device.orientation }}
{{ trmnl.device.firmware_version }}
{{ trmnl.device.refresh_interval_seconds }}
{{ trmnl.system.timestamp_utc }}
```

### Advanced Liquid & TRMNL Custom Filters
See [Advanced Liquid](https://help.trmnl.com/en/articles/10693981-advanced-liquid) and [Custom Plugin Filters](https://help.trmnl.com/en/articles/10347358-custom-plugin-filters):
```liquid
<!-- Convert UTC ISO8601 date to user's local timezone -->
{{ timestamp | date: "%s" | plus: trmnl.user.utc_offset | date: "%H:%M" }}

<!-- Localized word & date -->
{{ 'updated' | l_word: trmnl.user.locale }}
{{ '2026-11-30' | l_date: '%y %b', trmnl.user.locale }}

<!-- Numbers, currency & QR codes -->
{{ 1234567 | number_with_delimiter }}
{{ 10420 | number_to_currency }}
{{ 1.0 | divided_by: count | round: 2 }}
{{ "https://trmnl.com" | qr_code: 4, "m" }}

<!-- Random numbers, array push & unique IDs for Mashups -->
{% assign rand = "" | random_number: 1, 10 %}
{% assign list = list | push: "Next" %}
{% assign chart_id = "chart-" | append_random %}

<!-- JSON serialization for JS -->
const data = {{ payload | json }};
```

## Need Help?

- [TRMNL Framework 3.4 Docs](https://trmnl.com/framework/docs/3.4) & [Element Sizes](https://trmnl.com/framework/docs/3.4/element_sizes)
- [Private Plugins Guide](https://help.trmnl.com/en/articles/9510536-private-plugins) & [Recipe Best Practices](https://help.trmnl.com/en/articles/11395668-recipe-best-practices)
- [Custom Plugin Form Builder](https://help.trmnl.com/en/articles/10513740-custom-plugin-form-builder)
- [Advanced Liquid Guide](https://help.trmnl.com/en/articles/10693981-advanced-liquid)
- [`trmnlp` Testing Guide](https://github.com/usetrmnl/trmnlp/blob/main/docs/testing.md)
- [`AGENTS.md`](AGENTS.md) & [`.claude/skills/trmnl/SKILL.md`](.claude/skills/trmnl/SKILL.md)
