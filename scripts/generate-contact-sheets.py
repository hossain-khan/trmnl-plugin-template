#!/usr/bin/env python3
"""
Generate labeled 2x2 contact sheets in `_build/contact-sheets/` from `tests/images/`
so humans and AI agents can visually audit all renderings efficiently.

Groups by `<variation>-<device>-<orientation>` across all 4 views
(`full`, `half_horizontal`, `half_vertical`, `quadrant`).

Requires Pillow (`pip install pillow`) when run.
"""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT / "tests" / "images"
OUTPUT_DIR = ROOT / "_build" / "contact-sheets"
VIEWS = ("full", "half_horizontal", "half_vertical", "quadrant")


def main() -> int:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print(
            "Error: Pillow is required for contact sheets (`pip install pillow`).\n"
            "You can still inspect individual PNGs in tests/images/ directly.",
            file=sys.stderr,
        )
        return 1

    if not IMAGES_DIR.is_dir():
        print(f"Error: {IMAGES_DIR} not found. Run `npm run layout:report` first.", file=sys.stderr)
        return 1

    groups: dict[str, dict[str, Path]] = {}
    for png in sorted(IMAGES_DIR.glob("*.png")):
        stem = png.stem
        matched_view = None
        for view in VIEWS:
            suffix = f"-{view}"
            if stem.endswith(suffix):
                matched_view = view
                prefix = stem[: -len(suffix)]
                groups.setdefault(prefix, {})[view] = png
                break
        if matched_view is None:
            groups.setdefault(stem, {})[stem] = png

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUTPUT_DIR.glob("*.png"):
        old.unlink()

    cell_w, cell_h = 720, 520
    header_h = 34
    pad = 16
    sheet_w = pad * 3 + cell_w * 2
    sheet_h = pad * 3 + (cell_h + header_h) * 2 + 40

    count = 0
    for prefix, view_map in sorted(groups.items()):
        sheet = Image.new("RGB", (sheet_w, sheet_h), (242, 245, 243))
        draw = ImageDraw.Draw(sheet)
        draw.text((pad, 12), f"{prefix} (4 views)", fill=(20, 30, 26))

        for idx, view in enumerate(VIEWS):
            col = idx % 2
            row = idx // 2
            x0 = pad + col * (cell_w + pad)
            y0 = 40 + pad + row * (cell_h + header_h + pad)

            draw.rectangle(
                [x0, y0, x0 + cell_w, y0 + header_h + cell_h],
                fill=(255, 255, 255),
                outline=(190, 200, 196),
                width=2,
            )

            img_path = view_map.get(view)
            if not img_path:
                draw.text((x0 + 10, y0 + 10), f"{view} — MISSING", fill=(166, 30, 42))
                continue

            with Image.open(img_path) as im:
                orig_w, orig_h = im.size
                label = f"{view}  ({orig_w}x{orig_h})  —  {img_path.name}"
                draw.text((x0 + 10, y0 + 10), label, fill=(24, 34, 30))

                rgb = im.convert("RGB")
                rgb.thumbnail((cell_w - 16, cell_h - 16), Image.Resampling.LANCZOS)
                paste_x = x0 + (cell_w - rgb.width) // 2
                paste_y = y0 + header_h + (cell_h - rgb.height) // 2
                sheet.paste(rgb, (paste_x, paste_y))
                draw.rectangle(
                    [paste_x - 1, paste_y - 1, paste_x + rgb.width, paste_y + rgb.height],
                    outline=(160, 168, 165),
                    width=1,
                )

        out_file = OUTPUT_DIR / f"{prefix}.png"
        sheet.save(out_file)
        count += 1

    print(f"Generated {count} contact sheets in {OUTPUT_DIR.relative_to(ROOT).as_posix()}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
