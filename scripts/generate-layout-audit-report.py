#!/usr/bin/env python3
"""
Validate `docs/layout-audit/layout-render-assessments.json` against `tests/images/`
and generate the self-contained HTML report `docs/layout-audit/layout-audit-report.html`.

Python 3 standard library only — no third-party dependencies.
"""

from __future__ import annotations

import argparse
from collections import Counter
import html
import json
import os
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JSON = ROOT / "docs" / "layout-audit" / "layout-render-assessments.json"
DEFAULT_OUTPUT = ROOT / "docs" / "layout-audit" / "layout-audit-report.html"
IMAGES_DIR = ROOT / "tests" / "images"

REQUIRED_TOP_LEVEL_KEYS = (
    "schema_version",
    "title",
    "updated_at",
    "audited_commit",
    "source_gallery",
    "status_legend",
    "devices",
    "views",
    "variations",
    "findings",
    "renderings",
)
VALID_STATUSES = ("pass", "warning", "broken")
VALID_SEVERITIES = ("warning", "broken")
VALID_ORIENTATIONS = ("landscape", "portrait")
REQUIRED_RENDERING_KEYS = (
    "id",
    "variation",
    "device",
    "orientation",
    "view",
    "image",
    "status",
    "issue_ids",
    "assessment",
)


def fail(message: str) -> None:
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def expect_non_empty_str(value: Any, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(f"{context} must be a non-empty string.")
    return value


def validate_data(data: Any, images_dir: Path) -> None:
    if not isinstance(data, dict):
        fail("Top-level JSON value must be an object.")

    missing_top = [k for k in REQUIRED_TOP_LEVEL_KEYS if k not in data]
    if missing_top:
        fail(f"Missing required top-level key(s): {', '.join(missing_top)}")

    if data["schema_version"] != 1:
        fail(f"Unsupported schema_version: {data['schema_version']!r} (expected 1).")

    expect_non_empty_str(data["title"], "title")
    expect_non_empty_str(data["updated_at"], "updated_at")
    expect_non_empty_str(data["audited_commit"], "audited_commit")
    expect_non_empty_str(data["source_gallery"], "source_gallery")

    # Validate status_legend
    legend = data["status_legend"]
    if not isinstance(legend, dict):
        fail("status_legend must be an object.")
    for status in VALID_STATUSES:
        entry = legend.get(status)
        if not isinstance(entry, dict):
            fail(f"status_legend.{status} must be an object.")
        for field in ("icon", "label", "description"):
            expect_non_empty_str(entry.get(field), f"status_legend.{status}.{field}")

    # Validate devices, views, variations
    for cat_name, req_fields in (
        ("devices", ("label", "dimensions")),
        ("views", ("label", "dimensions")),
        ("variations", ("label", "description")),
    ):
        cat = data[cat_name]
        if not isinstance(cat, dict) or not cat:
            fail(f"{cat_name} must be a non-empty object.")
        for key, item in cat.items():
            if not isinstance(item, dict):
                fail(f"{cat_name}.{key} must be an object.")
            for field in req_fields:
                expect_non_empty_str(item.get(field), f"{cat_name}.{key}.{field}")

    # Validate findings
    findings = data["findings"]
    if not isinstance(findings, dict):
        fail("findings must be an object.")
    for fid, finding in findings.items():
        if not isinstance(finding, dict):
            fail(f"findings.{fid} must be an object.")
        sev = finding.get("severity")
        if sev not in VALID_SEVERITIES:
            fail(
                f"findings.{fid}.severity must be one of {VALID_SEVERITIES}, got {sev!r}."
            )
        for field in ("title", "description", "fix"):
            expect_non_empty_str(finding.get(field), f"findings.{fid}.{field}")

    # Validate renderings
    renderings = data["renderings"]
    if not isinstance(renderings, list) or not renderings:
        fail("renderings must be a non-empty array.")

    seen_ids: set[str] = set()
    covered_images: set[Path] = set()
    devices = data["devices"]
    views = data["views"]
    variations = data["variations"]

    for idx, item in enumerate(renderings):
        ctx = f"renderings[{idx}]"
        if not isinstance(item, dict):
            fail(f"{ctx} must be an object.")

        missing_keys = [k for k in REQUIRED_RENDERING_KEYS if k not in item]
        if missing_keys:
            fail(f"{ctx} is missing required key(s): {', '.join(missing_keys)}")

        rid = expect_non_empty_str(item["id"], f"{ctx}.id")
        if rid in seen_ids:
            fail(f"Duplicate rendering id: {rid!r}")
        seen_ids.add(rid)

        if item["variation"] not in variations:
            fail(
                f"{ctx} ({rid}): unknown variation {item['variation']!r} "
                f"(expected one of {list(variations.keys())})."
            )
        if item["device"] not in devices:
            fail(
                f"{ctx} ({rid}): unknown device {item['device']!r} "
                f"(expected one of {list(devices.keys())})."
            )
        if item["orientation"] not in VALID_ORIENTATIONS:
            fail(
                f"{ctx} ({rid}): invalid orientation {item['orientation']!r} "
                f"(expected one of {VALID_ORIENTATIONS})."
            )
        if item["view"] not in views:
            fail(
                f"{ctx} ({rid}): unknown view {item['view']!r} "
                f"(expected one of {list(views.keys())})."
            )

        expect_non_empty_str(item["assessment"], f"{ctx} ({rid}).assessment")

        issue_ids = item["issue_ids"]
        if not isinstance(issue_ids, list):
            fail(f"{ctx} ({rid}).issue_ids must be an array.")

        severities: list[str] = []
        for iid in issue_ids:
            if not isinstance(iid, str) or iid not in findings:
                fail(f"{ctx} ({rid}): unknown finding id {iid!r} in issue_ids.")
            severities.append(findings[iid]["severity"])

        if not issue_ids:
            expected_status = "pass"
        elif "broken" in severities:
            expected_status = "broken"
        else:
            expected_status = "warning"

        if item["status"] != expected_status:
            fail(
                f"{ctx} ({rid}): status is {item['status']!r} but issue_ids "
                f"{issue_ids!r} require status {expected_status!r}."
            )

        img_rel = expect_non_empty_str(item["image"], f"{ctx} ({rid}).image")
        img_path = (ROOT / img_rel).resolve()
        if not img_path.is_file():
            fail(f"{ctx} ({rid}): referenced image does not exist on disk: {img_rel}")
        covered_images.add(img_path)

    # Ensure every tests/images/*.png file on disk is covered
    if not images_dir.is_dir():
        fail(
            f"Images directory not found: {images_dir}. "
            "Run `./bin/trmnlp test --report report && npm run layout:report` first."
        )

    disk_pngs = sorted(p.resolve() for p in images_dir.glob("*.png") if p.is_file())
    if not disk_pngs:
        fail(
            f"No PNG screenshots found in {images_dir.relative_to(ROOT)}. "
            "Run `./bin/trmnlp test --report report && npm run layout:report` first."
        )

    unassessed = [
        p.relative_to(ROOT).as_posix() for p in disk_pngs if p not in covered_images
    ]
    if unassessed:
        preview = "\n  - ".join(unassessed[:20])
        more = (
            f"\n  ... and {len(unassessed) - 20} more"
            if len(unassessed) > 20
            else ""
        )
        fail(
            f"{len(unassessed)} screenshot(s) in tests/images/ are not assessed in the JSON:\n"
            f"  - {preview}{more}\n"
            "Run `npm run layout:report`, visually review the new screenshots, "
            "and update `docs/layout-audit/layout-render-assessments.json`."
        )


def pct(count: int, total: int) -> str:
    if total == 0:
        return "0.0%"
    return f"{(count / total) * 100:.1f}%"


def rel_posix(target: Path, base_dir: Path) -> str:
    return Path(os.path.relpath(target, base_dir)).as_posix()


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def render_html(data: dict[str, Any], output_path: Path) -> str:
    renderings: list[dict[str, Any]] = data["renderings"]
    findings: dict[str, dict[str, Any]] = data["findings"]
    devices: dict[str, dict[str, str]] = data["devices"]
    views: dict[str, dict[str, str]] = data["views"]
    variations: dict[str, dict[str, str]] = data["variations"]
    legend: dict[str, dict[str, str]] = data["status_legend"]

    total = len(renderings)
    status_counts = Counter(r["status"] for r in renderings)
    pass_count = status_counts["pass"]
    warn_count = status_counts["warning"]
    broken_count = status_counts["broken"]

    # Counts per variation
    var_stats: dict[str, Counter[str]] = {vid: Counter() for vid in variations}
    finding_counts: Counter[str] = Counter()
    for r in renderings:
        var_stats[r["variation"]][r["status"]] += 1
        var_stats[r["variation"]]["total"] += 1
        for fid in r["issue_ids"]:
            finding_counts[fid] += 1

    # Section 1: Variation summary rows
    var_rows_html: list[str] = []
    for vid, vinfo in variations.items():
        st = var_stats[vid]
        var_rows_html.append(
            f"""
            <tr>
              <td>
                <div class="cell-title">{esc(vinfo["label"])}</div>
                <div class="mono-id">{esc(vid)}</div>
              </td>
              <td>{esc(vinfo["description"])}</td>
              <td class="num"><span class="pill pill--pass">{st["pass"]}</span></td>
              <td class="num"><span class="pill pill--warning">{st["warning"]}</span></td>
              <td class="num"><span class="pill pill--broken">{st["broken"]}</span></td>
              <td class="num"><strong>{st["total"]}</strong></td>
              <td class="actions-col">
                <button type="button" class="btn-link" data-jump-variation="{esc(vid)}">
                  Filter &rarr;
                </button>
              </td>
            </tr>
            """
        )

    # Section 2: Findings catalog rows
    if findings:
        sorted_findings = sorted(
            findings.items(),
            key=lambda kv: (0 if kv[1]["severity"] == "broken" else 1, -finding_counts[kv[0]], kv[0]),
        )
        finding_rows_html: list[str] = []
        for fid, fobj in sorted_findings:
            sev = fobj["severity"]
            sev_icon = legend[sev]["icon"]
            sev_label = legend[sev]["label"]
            affected = finding_counts[fid]
            finding_rows_html.append(
                f"""
                <tr>
                  <td>
                    <span class="pill pill--{esc(sev)}">{esc(sev_icon)} {esc(sev_label)}</span>
                  </td>
                  <td>
                    <div class="cell-title">{esc(fobj["title"])}</div>
                    <div class="mono-id">{esc(fid)}</div>
                  </td>
                  <td class="num"><strong>{affected}</strong></td>
                  <td>{esc(fobj["description"])}</td>
                  <td>{esc(fobj["fix"])}</td>
                </tr>
                """
            )
        findings_body_html = "".join(finding_rows_html)
    else:
        findings_body_html = (
            '<tr><td colspan="5" class="empty-cell">'
            "No findings recorded — all renderings passed visual audit."
            "</td></tr>"
        )

    # Section 3: Detailed rendering rows
    detail_rows_html: list[str] = []
    out_dir = output_path.parent
    for r in renderings:
        vid = r["variation"]
        did = r["device"]
        orient = r["orientation"]
        view_id = r["view"]
        status = r["status"]
        vinfo = variations[vid]
        dinfo = devices[did]
        view_info = views[view_id]
        st_info = legend[status]

        img_src = rel_posix(ROOT / r["image"], out_dir)
        caption = (
            f"{vinfo['label']} ({vid}) · {dinfo['label']} ({did}) · "
            f"{orient} · {view_info['label']} ({view_info['dimensions']})"
        )

        issue_titles: list[str] = []
        issues_html_parts: list[str] = []
        for fid in r["issue_ids"]:
            fobj = findings[fid]
            issue_titles.append(fobj["title"])
            fsev = fobj["severity"]
            issues_html_parts.append(
                f"""
                <details class="issue-box issue-box--{esc(fsev)}">
                  <summary>
                    <span class="pill pill--{esc(fsev)} pill--xs">{esc(legend[fsev]["icon"])} {esc(fsev)}</span>
                    <span class="issue-title">{esc(fobj["title"])}</span>
                    <span class="mono-id">{esc(fid)}</span>
                  </summary>
                  <div class="issue-body">
                    <p><strong>Issue:</strong> {esc(fobj["description"])}</p>
                    <p><strong>Framework 3.4 Fix:</strong> {esc(fobj["fix"])}</p>
                  </div>
                </details>
                """
            )
        issues_cell_html = (
            "".join(issues_html_parts)
            if issues_html_parts
            else '<span class="muted">None</span>'
        )

        search_blob = " ".join(
            [
                r["id"],
                vid,
                vinfo["label"],
                did,
                dinfo["label"],
                orient,
                view_id,
                view_info["label"],
                status,
                r["assessment"],
                " ".join(r["issue_ids"]),
                " ".join(issue_titles),
            ]
        ).lower()

        detail_rows_html.append(
            f"""
            <tr
              data-status="{esc(status)}"
              data-variation="{esc(vid)}"
              data-device="{esc(did)}"
              data-orientation="{esc(orient)}"
              data-view="{esc(view_id)}"
              data-search="{esc(search_blob)}"
            >
              <td>
                <div class="cell-title">{esc(vinfo["label"])}</div>
                <div class="mono-id">{esc(vid)}</div>
              </td>
              <td>
                <div class="cell-title">{esc(dinfo["label"])}</div>
                <div class="meta-line">
                  <span class="mono-id">{esc(did)}</span> ·
                  <span class="badge-orient">{esc(orient)}</span>
                </div>
                <div class="meta-dim">{esc(dinfo["dimensions"])}</div>
              </td>
              <td>
                <div class="cell-title">{esc(view_info["label"])}</div>
                <div class="meta-dim">{esc(view_info["dimensions"])}</div>
              </td>
              <td class="thumb-cell">
                <button
                  type="button"
                  class="thumb-btn"
                  data-lightbox-src="{esc(img_src)}"
                  data-lightbox-caption="{esc(caption)}"
                  aria-label="Inspect full screenshot for {esc(r['id'])}"
                >
                  <img src="{esc(img_src)}" alt="{esc(caption)}" loading="lazy" />
                </button>
              </td>
              <td>
                <span class="pill pill--{esc(status)}">{esc(st_info["icon"])} {esc(st_info["label"])}</span>
              </td>
              <td class="assessment-cell">{esc(r["assessment"])}</td>
              <td class="issues-cell">{issues_cell_html}</td>
            </tr>
            """
        )

    # Filter options
    var_options = "\n".join(
        f'<option value="{esc(vid)}">{esc(v["label"])} ({esc(vid)})</option>'
        for vid, v in variations.items()
    )
    dev_options = "\n".join(
        f'<option value="{esc(did)}">{esc(d["label"])} ({esc(did)})</option>'
        for did, d in devices.items()
    )
    view_options = "\n".join(
        f'<option value="{esc(vid)}">{esc(v["label"])} ({esc(vid)})</option>'
        for vid, v in views.items()
    )

    legend_cards_html = "\n".join(
        f"""
        <div class="legend-card legend-card--{esc(st)}">
          <div class="legend-head">
            <span class="pill pill--{esc(st)}">{esc(legend[st]["icon"])} {esc(legend[st]["label"])}</span>
          </div>
          <p>{esc(legend[st]["description"])}</p>
        </div>
        """
        for st in VALID_STATUSES
    )

    subtitle = data.get("subtitle") or (
        f"{len(variations)} variations × {len(devices)} devices × "
        f"2 orientations × {len(views)} views = {total} renderings"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(data["title"])}</title>
  <style>
    :root {{
      --bg: #f6f8f7;
      --surface: #ffffff;
      --surface-alt: #f1f5f3;
      --border: #d7e0dc;
      --text: #18221e;
      --muted: #52635c;
      --accent: #1d6f52;
      --accent-soft: #e6f4ee;
      --pass-bg: #e7f6ed;
      --pass-fg: #146c43;
      --pass-bd: #b7e4c7;
      --warn-bg: #fff6e0;
      --warn-fg: #8a5300;
      --warn-bd: #f5d38c;
      --broken-bg: #fdebec;
      --broken-fg: #a61e2a;
      --broken-bd: #f3b7bd;
      --radius: 10px;
      --shadow: 0 1px 3px rgba(16, 24, 20, 0.06);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      font-size: 14px;
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .wrap {{
      max-width: 1480px;
      margin: 0 auto;
      padding: 24px 20px 64px;
    }}
    .hero {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px 28px;
      box-shadow: var(--shadow);
      margin-bottom: 20px;
    }}
    .hero-top {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
    }}
    .hero h1 {{
      margin: 0 0 6px;
      font-size: 24px;
      line-height: 1.25;
      letter-spacing: -0.01em;
    }}
    .hero-sub {{
      margin: 0;
      color: var(--muted);
      font-size: 14px;
    }}
    .hero-meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px 18px;
      margin-top: 14px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
      color: var(--muted);
      font-size: 13px;
    }}
    .hero-meta strong {{ color: var(--text); }}
    .stats-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }}
    .stat-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
      box-shadow: var(--shadow);
    }}
    .stat-label {{
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      margin-bottom: 6px;
    }}
    .stat-value {{
      font-size: 28px;
      font-weight: 700;
      line-height: 1.1;
    }}
    .stat-pct {{
      font-size: 13px;
      color: var(--muted);
      margin-top: 4px;
    }}
    .stat-card--pass .stat-value {{ color: var(--pass-fg); }}
    .stat-card--warning .stat-value {{ color: var(--warn-fg); }}
    .stat-card--broken .stat-value {{ color: var(--broken-fg); }}
    .legend-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 14px;
      margin-bottom: 24px;
    }}
    .legend-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 14px 16px;
      box-shadow: var(--shadow);
    }}
    .legend-card p {{
      margin: 8px 0 0;
      color: var(--muted);
      font-size: 13px;
    }}
    .section {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px 22px;
      box-shadow: var(--shadow);
      margin-bottom: 22px;
    }}
    .section h2 {{
      margin: 0 0 6px;
      font-size: 18px;
    }}
    .section-desc {{
      margin: 0 0 16px;
      color: var(--muted);
      font-size: 13px;
    }}
    .table-wrap {{
      overflow-x: auto;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }}
    th, td {{
      text-align: left;
      vertical-align: top;
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
    }}
    thead th {{
      background: var(--surface-alt);
      font-weight: 600;
      color: var(--text);
      position: sticky;
      top: 0;
      z-index: 2;
      white-space: nowrap;
    }}
    tbody tr:hover {{
      background: #fafcfb;
    }}
    .num {{ text-align: right; white-space: nowrap; }}
    .cell-title {{ font-weight: 600; color: var(--text); }}
    .mono-id {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 11px;
      color: var(--muted);
    }}
    .meta-line {{ margin-top: 2px; }}
    .meta-dim {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
    .badge-orient {{
      display: inline-block;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 0 5px;
      font-size: 11px;
      text-transform: capitalize;
    }}
    .pill {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      border: 1px solid transparent;
      white-space: nowrap;
    }}
    .pill--xs {{ padding: 1px 7px; font-size: 11px; }}
    .pill--pass {{ background: var(--pass-bg); color: var(--pass-fg); border-color: var(--pass-bd); }}
    .pill--warning {{ background: var(--warn-bg); color: var(--warn-fg); border-color: var(--warn-bd); }}
    .pill--broken {{ background: var(--broken-bg); color: var(--broken-fg); border-color: var(--broken-bd); }}
    .btn-link {{
      background: var(--accent-soft);
      color: var(--accent);
      border: 1px solid var(--pass-bd);
      border-radius: 6px;
      padding: 5px 10px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
    }}
    .btn-link:hover {{ background: #d6eee3; }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 14px;
      padding: 12px;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      border-radius: 8px;
    }}
    .seg-group {{
      display: inline-flex;
      border: 1px solid var(--border);
      border-radius: 6px;
      overflow: hidden;
      background: var(--surface);
    }}
    .seg-btn {{
      border: 0;
      border-right: 1px solid var(--border);
      background: transparent;
      padding: 6px 11px;
      font-size: 12px;
      font-weight: 600;
      color: var(--muted);
      cursor: pointer;
    }}
    .seg-btn:last-child {{ border-right: 0; }}
    .seg-btn.active {{
      background: var(--accent);
      color: #ffffff;
    }}
    .controls select,
    .controls input[type="search"] {{
      padding: 6px 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
      background: var(--surface);
      color: var(--text);
      font-size: 13px;
    }}
    .controls input[type="search"] {{
      min-width: 220px;
      flex: 1 1 220px;
    }}
    .btn-reset {{
      padding: 6px 12px;
      border: 1px solid var(--border);
      border-radius: 6px;
      background: var(--surface);
      color: var(--text);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn-reset:hover {{ background: #e9efec; }}
    .row-count {{
      margin-left: auto;
      font-size: 12px;
      color: var(--muted);
      font-weight: 600;
      white-space: nowrap;
    }}
    .thumb-cell {{ width: 170px; }}
    .thumb-btn {{
      display: block;
      padding: 3px;
      border: 1px solid var(--border);
      border-radius: 6px;
      background: #ffffff;
      cursor: zoom-in;
      transition: border-color 0.15s ease, transform 0.15s ease;
    }}
    .thumb-btn:hover {{
      border-color: var(--accent);
      transform: scale(1.02);
    }}
    .thumb-btn img {{
      display: block;
      max-width: 150px;
      max-height: 110px;
      width: auto;
      height: auto;
      object-fit: contain;
    }}
    .assessment-cell {{ min-width: 240px; max-width: 360px; }}
    .issues-cell {{ min-width: 240px; max-width: 380px; }}
    .muted {{ color: var(--muted); }}
    .empty-cell {{ text-align: center; padding: 24px; color: var(--muted); }}
    .issue-box {{
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 6px 9px;
      margin-bottom: 6px;
      background: var(--surface-alt);
    }}
    .issue-box:last-child {{ margin-bottom: 0; }}
    .issue-box--warning {{ border-color: var(--warn-bd); background: #fffcf4; }}
    .issue-box--broken {{ border-color: var(--broken-bd); background: #fff7f7; }}
    .issue-box summary {{
      cursor: pointer;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      font-weight: 600;
    }}
    .issue-body {{
      margin-top: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--border);
      font-size: 12px;
    }}
    .issue-body p {{ margin: 0 0 6px; }}
    .issue-body p:last-child {{ margin-bottom: 0; }}
    .lightbox {{
      position: fixed;
      inset: 0;
      background: rgba(15, 22, 19, 0.85);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 24px;
      z-index: 999;
    }}
    .lightbox.open {{ display: flex; }}
    .lightbox-inner {{
      background: #ffffff;
      border-radius: 10px;
      max-width: 94vw;
      max-height: 92vh;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      box-shadow: 0 12px 40px rgba(0, 0, 0, 0.35);
    }}
    .lightbox-inner img {{
      max-width: 88vw;
      max-height: 76vh;
      object-fit: contain;
      border: 1px solid var(--border);
      background: #f8faf9;
    }}
    .lightbox-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      font-size: 13px;
      color: var(--text);
    }}
    .lightbox-close {{
      border: 1px solid var(--border);
      background: var(--surface-alt);
      border-radius: 6px;
      padding: 4px 10px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }}
    @media print {{
      body {{ background: #ffffff; }}
      .controls, .actions-col, .btn-link, .lightbox {{ display: none !important; }}
      thead th {{ position: static !important; }}
      .section, .hero, .stat-card, .legend-card {{ box-shadow: none; break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div class="hero-top">
        <div>
          <h1>{esc(data["title"])}</h1>
          <p class="hero-sub">{esc(subtitle)}</p>
        </div>
        <div>
          <a class="btn-link" href="README.md">Audit Workflow README &rarr;</a>
        </div>
      </div>
      <div class="hero-meta">
        <span>Updated: <strong>{esc(data["updated_at"])}</strong></span>
        <span>Commit: <strong class="mono-id">{esc(data["audited_commit"])}</strong></span>
        <span>Source: <strong>{esc(data["source_gallery"])}</strong></span>
        <span>Summary: <strong>{esc(legend["pass"]["icon"])} {pass_count} · {esc(legend["warning"]["icon"])} {warn_count} · {esc(legend["broken"]["icon"])} {broken_count}</strong></span>
      </div>
    </header>

    <section class="stats-grid" aria-label="Audit Summary">
      <div class="stat-card">
        <div class="stat-label">Total Renderings</div>
        <div class="stat-value">{total}</div>
        <div class="stat-pct">100.0% of tests/images/</div>
      </div>
      <div class="stat-card stat-card--pass">
        <div class="stat-label">{esc(legend["pass"]["icon"])} {esc(legend["pass"]["label"])}</div>
        <div class="stat-value">{pass_count}</div>
        <div class="stat-pct">{pct(pass_count, total)}</div>
      </div>
      <div class="stat-card stat-card--warning">
        <div class="stat-label">{esc(legend["warning"]["icon"])} {esc(legend["warning"]["label"])}</div>
        <div class="stat-value">{warn_count}</div>
        <div class="stat-pct">{pct(warn_count, total)}</div>
      </div>
      <div class="stat-card stat-card--broken">
        <div class="stat-label">{esc(legend["broken"]["icon"])} {esc(legend["broken"]["label"])}</div>
        <div class="stat-value">{broken_count}</div>
        <div class="stat-pct">{pct(broken_count, total)}</div>
      </div>
    </section>

    <section class="legend-grid" aria-label="Status Legend">
      {legend_cards_html}
    </section>

    <section class="section" id="variation-summary">
      <h2>1. Variation Summary</h2>
      <p class="section-desc">Breakdown of visual audit results across every test scenario. Click Filter to inspect a scenario in the detailed table below.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Variation</th>
              <th>Description</th>
              <th class="num">{esc(legend["pass"]["label"])}</th>
              <th class="num">{esc(legend["warning"]["label"])}</th>
              <th class="num">{esc(legend["broken"]["label"])}</th>
              <th class="num">Total</th>
              <th class="actions-col">Action</th>
            </tr>
          </thead>
          <tbody>
            {"".join(var_rows_html)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="section" id="findings-catalog">
      <h2>2. Findings Catalog</h2>
      <p class="section-desc">Reusable visual issues observed across screenshots, paired with concrete TRMNL Framework 3.4 + Liquid fixes.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Severity</th>
              <th>Finding</th>
              <th class="num">Affected</th>
              <th>Description</th>
              <th>Framework 3.4 Fix</th>
            </tr>
          </thead>
          <tbody>
            {findings_body_html}
          </tbody>
        </table>
      </div>
    </section>

    <section class="section" id="detailed-assessments">
      <h2>3. Detailed Rendering Assessment</h2>
      <p class="section-desc">Every screenshot in <code>tests/images/</code> with per-render visual notes and expandable issue details. Click any thumbnail to zoom.</p>

      <div class="controls" role="region" aria-label="Filter renderings">
        <div class="seg-group" role="group" aria-label="Filter by status">
          <button type="button" class="seg-btn active" data-status-filter="all">All</button>
          <button type="button" class="seg-btn" data-status-filter="pass">{esc(legend["pass"]["icon"])} Pass</button>
          <button type="button" class="seg-btn" data-status-filter="warning">{esc(legend["warning"]["icon"])} Warning</button>
          <button type="button" class="seg-btn" data-status-filter="broken">{esc(legend["broken"]["icon"])} Broken</button>
        </div>

        <select id="filter-variation" aria-label="Filter by variation">
          <option value="all">All variations</option>
          {var_options}
        </select>

        <select id="filter-device" aria-label="Filter by device">
          <option value="all">All devices</option>
          {dev_options}
        </select>

        <select id="filter-orientation" aria-label="Filter by orientation">
          <option value="all">All orientations</option>
          <option value="landscape">Landscape</option>
          <option value="portrait">Portrait</option>
        </select>

        <select id="filter-view" aria-label="Filter by view">
          <option value="all">All views</option>
          {view_options}
        </select>

        <input id="filter-search" type="search" placeholder="Search assessments, findings, devices..." aria-label="Search renderings" />

        <button type="button" id="filter-reset" class="btn-reset">Reset</button>

        <span id="row-count" class="row-count">Showing {total} of {total}</span>
      </div>

      <div class="table-wrap">
        <table id="details-table">
          <thead>
            <tr>
              <th>Variation</th>
              <th>Device &amp; Orientation</th>
              <th>View</th>
              <th>Preview</th>
              <th>Status</th>
              <th>Assessment</th>
              <th>Issues</th>
            </tr>
          </thead>
          <tbody>
            {"".join(detail_rows_html)}
          </tbody>
        </table>
      </div>
    </section>
  </div>

  <div id="lightbox" class="lightbox" role="dialog" aria-modal="true" aria-label="Screenshot preview">
    <div class="lightbox-inner">
      <div class="lightbox-bar">
        <span id="lightbox-caption"></span>
        <button type="button" id="lightbox-close" class="lightbox-close">Close (Esc)</button>
      </div>
      <img id="lightbox-img" src="" alt="" />
    </div>
  </div>

  <script>
    (function () {{
      var statusFilter = "all";
      var rows = Array.prototype.slice.call(document.querySelectorAll("#details-table tbody tr"));
      var totalRows = rows.length;
      var segBtns = Array.prototype.slice.call(document.querySelectorAll(".seg-btn"));
      var varSel = document.getElementById("filter-variation");
      var devSel = document.getElementById("filter-device");
      var orientSel = document.getElementById("filter-orientation");
      var viewSel = document.getElementById("filter-view");
      var searchInput = document.getElementById("filter-search");
      var resetBtn = document.getElementById("filter-reset");
      var rowCount = document.getElementById("row-count");

      function applyFilters() {{
        var v = varSel.value;
        var d = devSel.value;
        var o = orientSel.value;
        var vw = viewSel.value;
        var q = searchInput.value.trim().toLowerCase();
        var visible = 0;

        rows.forEach(function (row) {{
          var ok =
            (statusFilter === "all" || row.dataset.status === statusFilter) &&
            (v === "all" || row.dataset.variation === v) &&
            (d === "all" || row.dataset.device === d) &&
            (o === "all" || row.dataset.orientation === o) &&
            (vw === "all" || row.dataset.view === vw) &&
            (!q || row.dataset.search.indexOf(q) !== -1);
          row.style.display = ok ? "" : "none";
          if (ok) visible += 1;
        }});

        rowCount.textContent = "Showing " + visible + " of " + totalRows;
      }}

      segBtns.forEach(function (btn) {{
        btn.addEventListener("click", function () {{
          statusFilter = btn.dataset.statusFilter;
          segBtns.forEach(function (b) {{
            b.classList.toggle("active", b === btn);
          }});
          applyFilters();
        }});
      }});

      [varSel, devSel, orientSel, viewSel].forEach(function (el) {{
        el.addEventListener("change", applyFilters);
      }});
      searchInput.addEventListener("input", applyFilters);

      resetBtn.addEventListener("click", function () {{
        statusFilter = "all";
        segBtns.forEach(function (b) {{
          b.classList.toggle("active", b.dataset.statusFilter === "all");
        }});
        varSel.value = "all";
        devSel.value = "all";
        orientSel.value = "all";
        viewSel.value = "all";
        searchInput.value = "";
        applyFilters();
      }});

      document.querySelectorAll("[data-jump-variation]").forEach(function (btn) {{
        btn.addEventListener("click", function () {{
          varSel.value = btn.dataset.jumpVariation;
          applyFilters();
          document.getElementById("detailed-assessments").scrollIntoView({{ behavior: "smooth" }});
        }});
      }});

      // Lightbox
      var lightbox = document.getElementById("lightbox");
      var lbImg = document.getElementById("lightbox-img");
      var lbCaption = document.getElementById("lightbox-caption");
      var lbClose = document.getElementById("lightbox-close");

      function closeLightbox() {{
        lightbox.classList.remove("open");
        lbImg.src = "";
      }}

      document.querySelectorAll(".thumb-btn").forEach(function (btn) {{
        btn.addEventListener("click", function () {{
          lbImg.src = btn.dataset.lightboxSrc;
          lbImg.alt = btn.dataset.lightboxCaption;
          lbCaption.textContent = btn.dataset.lightboxCaption;
          lightbox.classList.add("open");
        }});
      }});

      lbClose.addEventListener("click", closeLightbox);
      lightbox.addEventListener("click", function (e) {{
        if (e.target === lightbox) closeLightbox();
      }});
      document.addEventListener("keydown", function (e) {{
        if (e.key === "Escape" && lightbox.classList.contains("open")) closeLightbox();
      }});
    }})();
  </script>
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate layout-render-assessments.json and generate the static HTML audit report."
    )
    parser.add_argument(
        "--json",
        type=Path,
        default=DEFAULT_JSON,
        help=f"Path to assessments JSON (default: {DEFAULT_JSON.relative_to(ROOT)})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Path to output HTML report (default: {DEFAULT_OUTPUT.relative_to(ROOT)})",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    json_path = args.json if args.json.is_absolute() else (ROOT / args.json)
    output_path = args.output if args.output.is_absolute() else (ROOT / args.output)

    if not json_path.is_file():
        fail(f"Assessments JSON not found: {json_path}")

    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON in {json_path}: {exc}")

    validate_data(data, IMAGES_DIR)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    html_content = render_html(data, output_path)
    output_path.write_text(html_content, encoding="utf-8")

    counts = Counter(r["status"] for r in data["renderings"])
    rel_out = (
        output_path.relative_to(ROOT).as_posix()
        if output_path.is_relative_to(ROOT)
        else str(output_path)
    )
    print(
        f"Generated {rel_out} ({len(data['renderings'])} renderings: "
        f"✅ {counts['pass']} pass · ⚠️ {counts['warning']} warning · ❌ {counts['broken']} broken)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
