#!/usr/bin/env python3
"""Check rendered changes against a predeclared union of rectangles. Read-only inputs."""
import argparse
import json
import math
import sys
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path


def numbers(value, n):
    a = tuple(map(float, value.split(",")))
    if len(a) != n or not all(math.isfinite(x) for x in a):
        raise ValueError("Expected %d finite comma-separated values" % n)
    return a


def regions(args, count):
    boxes = defaultdict(list)
    for item in args.allow:
        prefix, colon, coords = item.partition(":")
        if not colon and count > 1:
            raise ValueError("For a multipage PDF use --allow PAGE:x0,y0,x1,y1")
        page = int(prefix) if colon else 1
        if not 1 <= page <= count:
            raise ValueError("Invalid page in " + item)
        x, y, r, b = numbers(coords if colon else prefix, 4)
        if not (0 <= x < r and 0 <= y < b):
            raise ValueError("Invalid rectangle " + item)
        boxes[page].append((x, y, r, b))
    if args.require_each and not boxes:
        raise ValueError("--require-each needs at least one --allow")
    return boxes


def render(pdf_page, dpi):
    from PIL import Image
    p = pdf_page.get_pixmap(dpi=dpi, alpha=False, annots=True)
    return Image.frombytes("RGB", (p.width, p.height), p.samples)


def compare(before, after, area, space, tolerance, preview):
    from PIL import Image, ImageChops, ImageDraw
    if before.size != after.size:
        raise ValueError("Canvas changed: %s to %s. Do not rescale to hide it." %
                         (before.size, after.size))
    w, h = before.size
    sw, sh = space
    if sw <= 0 or sh <= 0:
        raise ValueError("Coordinate space must be positive")
    if abs(sw * h - sh * w) > 1.5 * (sw + sh):
        raise ValueError("--space aspect ratio differs from the full rendered canvas")
    if before.mode != after.mode or before.mode not in ("RGB", "RGBA"):
        before, after = before.convert("RGBA"), after.convert("RGBA")
    delta = ImageChops.difference(before, after)
    diff = Image.new("L", (w, h), 0)
    for ch in delta.split():
        diff = ImageChops.lighter(ch, diff)
    changed = diff.point([255 * (n > tolerance) for n in range(256)])
    outside = changed.copy()
    draw = ImageDraw.Draw(outside)
    each = []
    for x, y, r, b in area:
        if r > sw + 1e-5 or b > sh + 1e-5:
            raise ValueError("Allowed rectangle extends past the canvas")
        l, u = math.floor(x * w / sw), math.floor(y * h / sh)
        rr, bb = min(w, math.ceil(r * w / sw)), min(h, math.ceil(b * h / sh))
        rect = (l, u, rr, bb)
        each.append(changed.crop(rect).histogram()[255])
        draw.rectangle((l, u, rr - 1, bb - 1), fill=0)
    result = {"pixels": [w, h], "changed": changed.histogram()[255],
              "per_region": each, "outside": outside.histogram()[255],
              "outside_bbox_px": outside.getbbox()}
    if preview and result["changed"]:
        preview.parent.mkdir(parents=True, exist_ok=True)
        muted = Image.blend(after.convert("RGB"), Image.new("RGB", (w, h), "white"), .68)
        muted.paste("#007C86", mask=changed)
        muted.paste("#DD1751", mask=outside)
        with preview.open("xb") as fp:
            muted.save(fp, "PNG")
        result["overlay"] = str(preview)
    return result


def run(a):
    from PIL import Image
    pdf = a.before.suffix.lower() == ".pdf"
    if pdf != (a.after.suffix.lower() == ".pdf"):
        raise ValueError("Compare two PDFs or two still images")
    if not pdf and a.same_text:
        raise ValueError("--same-text requires two PDFs")
    if not 0 <= a.tolerance < 255 or not 1 <= a.dpi <= 1200:
        raise ValueError("Use tolerance 0..254 and DPI 1..1200")
    custom = numbers(a.space, 2) if a.space else None
    rows, problems = [], []
    with ExitStack() as ctx:
        if pdf:
            import fitz
            docs = [ctx.enter_context(fitz.open(str(p))) for p in (a.before, a.after)]
            count = len(docs[0])
            if len(docs[1]) != count or count == 0:
                raise ValueError("PDF page count mismatch or empty file")
        else:
            count = 1
        allowed = regions(a, count)
        for i in range(1, count + 1):
            overlay = a.preview_dir / ("diff-%03d.png" % i) if a.preview_dir else None
            if pdf:
                p, q = (d[i - 1] for d in docs)
                if tuple(p.rect) != tuple(q.rect) or p.rotation != q.rotation:
                    raise ValueError("Page %d has a different size or rotation" % i)
                if a.same_text and p.get_text("text") != q.get_text("text"):
                    problems.append("page %d extracted text changed" % i)
                im, ref = render(p, a.dpi), render(q, a.dpi)
                units = (p.rect.width, p.rect.height)
            else:
                im, ref = (ctx.enter_context(Image.open(p)) for p in (a.before, a.after))
                if any(getattr(k, "n_frames", 1) != 1 for k in (im, ref)):
                    raise ValueError("Use still images")
                units = im.size
            row = compare(im, ref, allowed[i], custom or units, a.tolerance, overlay)
            if row["outside"]:
                problems.append("page %d contains changes outside the allowed region" % i)
            if a.require_each and 0 in row["per_region"]:
                problems.append("page %d has an unchanged requested region" % i)
            rows.append({"page": i, **row})
            del im, ref
    if a.require_change and not any(r["changed"] for r in rows):
        problems.append("No visible change")
    return {"ok": not problems, "tolerance": a.tolerance, "dpi": a.dpi if pdf else None,
            "checked_pages": len(rows), "pages": rows, "problems": problems}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--allow", action="append", default=[], metavar="[PAGE:]X0,Y0,X1,Y1",
                        help="Repeat for each box, origin top left, exclusive right/bottom. Pages start at 1.")
    parser.add_argument("--space", help="Full canvas W,H in user coordinates. Default pixels or PDF points.")
    parser.add_argument("--dpi", type=int, default=144)
    parser.add_argument("--tolerance", type=int, default=0, help="Largest per-channel difference to ignore")
    parser.add_argument("--same-text", action="store_true", help="Check PDF text extraction in content order")
    parser.add_argument("--require-change", action="store_true")
    parser.add_argument("--require-each", action="store_true", help="At least one changed pixel in every region")
    parser.add_argument("--preview-dir", type=Path, help="New overlay files: red outside, teal inside")
    args = parser.parse_args()
    try:
        report = run(args)
    except Exception as e:
        print("%s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
