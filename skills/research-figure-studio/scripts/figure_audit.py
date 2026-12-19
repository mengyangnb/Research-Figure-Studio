#!/usr/bin/env python3
"""Inspect SVG, PDF or PPTX structure. A check on objects, not a claim about scientific accuracy."""
import argparse
import base64
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import posixpath
import re
import sys
from urllib.parse import unquote_to_bytes
import xml.etree.ElementTree as ET
from zipfile import ZipFile


def tag(e):
    return e.tag.split("}")[-1]


def xml(b):
    if b"<!ENTITY" in b.upper():
        raise ValueError("Entity declarations are not supported")
    return ET.fromstring(b)


def svg(file, n):
    if n not in (1, None):
        raise ValueError("An SVG has one canvas")
    root = xml(file.read_bytes())
    if tag(root) != "svg":
        raise ValueError("Not an SVG document")
    ids = Counter(e.get("id") for e in root.iter() if e.get("id"))
    errors = ["duplicate id: " + k for k, v in ids.items() if v > 1]
    warnings, labels, images, refs, groups = [], [], [], set(), []
    kinds = Counter()
    view = root.get("viewBox","").replace(","," ").split()

    def covers_page(el, fraction):
        def dim(key,i):
            val = el.get(key,"")
            if val.endswith("%"):
                return float(val[:-1])/100
            if len(view)==4 and float(view[i])>0:
                return float(val.removesuffix("px"))/float(view[i])
            return float(val.removesuffix("px"))/float(root.get(key,"0").removesuffix("px"))
        try:
            return dim("width",2) >= fraction and dim("height",3) >= fraction
        except (ValueError,ZeroDivisionError):
            return False

    def visit(el, hidden=False):
        k = tag(el)
        style = re.sub(r"\s+", "", el.get("style", "")).lower()
        hidden = hidden or k in ("defs", "symbol", "clipPath", "mask", "marker", "pattern")
        hidden = hidden or el.get("display") == "none" or "display:none" in style
        hidden = hidden or el.get("visibility") == "hidden" or "visibility:hidden" in style
        hidden = hidden or el.get("opacity") == "0" or bool(re.search(r"(?:^|;)opacity:0(?:;|$)", style))
        for attr, val in el.attrib.items():
            if attr.split("}")[-1] == "href":
                if val.startswith("#"):
                    refs.add(val[1:])
                elif k in ("image", "use") and not val.startswith("data:"):
                    warnings.append("linked asset not checked: " + val[:100])
            refs.update(re.findall(r"""url\(['"]?#([^'")\s]+)""", val))
        if not hidden:
            if k == "rect" and covers_page(el, .9999):
                kinds["background"] += 1
            else:
                kinds[k] += 1
            if k == "image" and covers_page(el,.9):
                warnings.append("near-full canvas image; inspect layers and transforms")
            if k == "text":
                v = "".join(el.itertext()).strip()
                if v:
                    labels.append(v)
            if k == "g" and el.get("id"):
                groups.append(el.get("id"))
            if k == "image":
                src = el.get("href") or el.get("{http://www.w3.org/1999/xlink}href") or ""
                if not src:
                    errors.append("image with no source")
                elif src.startswith("data:"):
                    fmt, body = src.split(",", 1)
                    data = base64.b64decode("".join(body.split()), validate=True) if ";base64" in fmt else unquote_to_bytes(body)
                    if not data:
                        errors.append("empty embedded image")
                    images.append(sha256(data).hexdigest())
                else:
                    images.append("link:" + src)
        for child in el:
            visit(child, hidden)

    visit(root)
    errors.extend("unresolved SVG reference: #" + k for k in sorted(refs - set(ids)))
    count = sum(kinds[k] for k in "path rect line polyline polygon circle ellipse".split())
    if kinds["use"] or kinds["foreignObject"]:
        warnings.append("Inspect referenced symbols and foreignObject content in the target editor")
    if kinds["style"]:
        warnings.append("CSS visibility and inherited styles need a rendered check")
    if not groups:
        warnings.append("no named groups")
    if images and not labels:
        warnings.append("no live labels found outside images")
    yield dict(page=1, viewBox=root.get("viewBox"), vectors=count, named_groups=len(groups),
               group_examples=groups[:8], labels=labels, images=images, errors=errors, warnings=warnings)


def rels(z, member):
    base, name = posixpath.split(member)
    address = posixpath.join(base, "_rels", name + ".rels")
    if address not in z.namelist():
        return {}
    return {e.get("Id"): posixpath.normpath(posixpath.join(base, e.get("Target"))).lstrip("/")
            for e in xml(z.read(address)) if e.get("TargetMode") != "External"}


def pptx(file, n):
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
    with ZipFile(file) as z:
        master = "ppt/presentation.xml"
        root = xml(z.read(master))
        order = rels(z, master)
        slides = [order[e.get(rid+"id")] for e in root.findall("./{*}sldIdLst/{*}sldId")]
        sz = root.find("./{*}sldSz")
        dims = (int(sz.get("cx")), int(sz.get("cy"))) if sz is not None else None
        for i, member in enumerate(slides, 1):
            if n and i != n:
                continue
            tree = xml(z.read(member))
            links = rels(z, member)
            groups = tree.findall(".//{*}grpSp")
            names = [x.get("name") for g in groups for x in g.findall("./{*}nvGrpSpPr/{*}cNvPr")]
            objs = tree.findall(".//{*}sp")
            conn = len(tree.findall(".//{*}cxnSp"))
            eq = len(tree.findall(".//{*}oMath"))
            labels, images, errors, warnings = [], [], [], []
            geom = 0
            for obj in objs:
                nv_prop = obj.find("./{*}nvSpPr/{*}cNvPr")
                if nv_prop is not None and nv_prop.get("hidden") in ("1","true"):
                    continue
                extent = obj.find("./{*}spPr/{*}xfrm/{*}ext")
                geom_node = obj.find("./{*}spPr/{*}prstGeom")
                page_rect = (dims and extent is not None and geom_node is not None and
                             geom_node.get("prst") == "rect" and
                             all(int(extent.get(k)) >= .9999*v for k,v in zip(("cx","cy"),dims)))
                lines = ["".join(t.text or "" for t in p.iter() if tag(t) == "t")
                         for p in obj.findall("./{*}txBody/{*}p")]
                text = "\n".join(lines).strip()
                if text:
                    labels.append(text)
                nv = obj.find("./{*}nvSpPr/{*}cNvSpPr")
                if not page_rect and (nv is None or nv.get("txBox") not in ("1", "true")) and (obj.find("./{*}spPr/{*}prstGeom") is not None or obj.find("./{*}spPr/{*}custGeom") is not None):
                    geom += 1
            for pic in tree.findall(".//{*}pic"):
                blip = pic.find(".//{*}blip")
                ref = blip.get(rid+"embed") if blip is not None else None
                if ref not in links or links[ref] not in z.namelist():
                    errors.append("linked or missing picture")
                    continue
                images.append(sha256(z.read(links[ref])).hexdigest())
                extent = pic.find("./{*}spPr/{*}xfrm/{*}ext")
                if dims and extent is not None and all(int(extent.get(k)) >= .9 * v for k, v in zip(("cx","cy"), dims)):
                    warnings.append("near-full slide picture; verify individual object editability")
            charts = len(tree.findall(".//{*}chart"))
            yield dict(page=i, shapes=geom, connectors=conn, native_math=eq, charts=charts,
                       vectors=geom+conn+charts, groups=len(groups), group_examples=names[:8],
                       images=images, labels=labels, errors=errors, warnings=warnings)


def pdf(file, n, width_mm, minimum):
    import fitz
    with fitz.open(str(file)) as d:
        for p in d:
            if n and p.number + 1 != n:
                continue
            errors, warnings = [], []
            spans = [s for b in p.get_text("dict", flags=0)["blocks"] for line in b.get("lines", [])
                     for s in line["spans"] if s["text"].strip()]
            labels = [s["text"] for s in spans]
            ww = p.rect.width * 25.4 / 72
            scale = width_mm / ww if width_mm else 1.
            sizes = Counter(round(s["size"] * scale, 2) for s in spans)
            fonts = set()
            missing = set()
            for xref, ext, tp, base, *_ in p.get_fonts():
                fonts.add(base)
                if ext in ("n/a", "", "none") or xref == 0:
                    missing.add(base)
            if missing:
                warnings.append("check font embedding: " + ", ".join(sorted(missing)))
            if not labels:
                warnings.append("no extractable labels; check rasterization or outlines")
            if minimum and (not sizes or min(s["size"]*scale for s in spans) < minimum-1e-5):
                errors.append("text absent or below specified size, including subscripts")
            missing_glyphs = Counter()
            for run in p.get_texttrace():
                if run.get("type")==3 or run.get("opacity")==0:
                    continue
                for u,gid,*_ in run["chars"]:
                    if gid==0 and 0 <= u <= 0x10ffff and not chr(u).isspace():
                        missing_glyphs[run["font"]]+=1
            if missing_glyphs:
                warnings.append("possible .notdef glyphs; inspect rendered PDF")
            if any("\ufffd" in v for v in labels):
                warnings.append("replacement character in extracted text")
            imgs = p.get_image_info(hashes=True)
            ppis = []
            for img in imgs:
                a,b,c,d_,_,_ = img["transform"]
                w,h = math.hypot(a,b), math.hypot(c,d_)
                if w*h:
                    ppis.append(min(img["width"]/w, img["height"]/h)*72/scale)
            yield dict(page=p.number+1, width_mm=round(ww, 3), at_width_mm=round(width_mm or ww,3),
                       fonts=sorted(fonts), zero_glyphs_by_font=dict(missing_glyphs), font_pt_min=min(sizes,default=None),
                       font_pt_common=sizes.most_common(3), min_effective_ppi=round(min(ppis),1) if ppis else None,
                       vectors=len(p.get_drawings()), images=[im["digest"].hex() for im in imgs],
                       labels=labels, errors=errors, warnings=warnings)


def inspect(path, args):
    kind = path.suffix.lower()
    if kind == ".pdf":
        if args.native:
            raise ValueError("Use --native with SVG or PPTX, not PDF")
        result = list(pdf(path, args.page, args.width_mm, args.min_pt))
    else:
        if args.min_pt or args.width_mm or args.strict_glyphs:
            raise ValueError("Sizing and glyph checks apply to PDF only")
        if kind not in (".svg", ".pptx"):
            raise ValueError("Expected .svg, .pdf, or .pptx")
        result = list((svg if kind == ".svg" else pptx)(path, args.page))
    if not result:
        raise ValueError("No matching pages")
    return result


def compare(new, old, key):
    a, b = Counter(old[key]), Counter(new[key])
    if any(str(v).startswith("link:") for v in list(a)+list(b)) and key == "images":
        new["errors"].append("cannot verify unembedded image bytes")
    changed = {"removed": sum((a-b).values()), "added": sum((b-a).values())}
    new[key + "_delta"] = changed
    if any(changed.values()):
        new["errors"].append("changed " + key)


def run(a):
    if any(v is not None and (v <= 0 or not math.isfinite(v)) for v in (a.width_mm,a.min_pt,a.page)):
        raise ValueError("Page and dimensions must be positive")
    if bool(a.against) != bool(a.lock_text or a.lock_images):
        raise ValueError("Use --against with --lock-text and/or --lock-images")
    if a.against and a.against.suffix.lower() != a.file.suffix.lower():
        raise ValueError("Compare the same file type")
    if a.file.suffix.lower() != ".pptx" and (a.connectors or a.equations):
        raise ValueError("--connectors and --equations apply only to PPTX")
    pages = inspect(a.file, a)
    issues = []
    if a.against:
        old = inspect(a.against, a)
        if len(old) != len(pages):
            issues.append("page count changed")
        for new, prior in zip(pages,old):
            for key, flag in (("labels",a.lock_text),("images",a.lock_images)):
                if flag:
                    compare(new, prior, key)
    all_text = "\n".join(t for p in pages for t in p["labels"])
    for phrase in a.expect:
        if phrase not in all_text:
            issues.append("missing text: " + phrase)
    for p in pages:
        if a.strict_glyphs and (p["zero_glyphs_by_font"] or any("\ufffd" in s for s in p["labels"])):
            p["errors"].append("possible missing glyphs in rendered PDF")
        if a.live_text and not p["labels"]:
            p["errors"].append("no live text found")
        if a.native and (not p["labels"] or not p["vectors"]):
            p["errors"].append("expected live text and native geometry")
        if a.connectors and not p["connectors"]:
            p["errors"].append("no native connectors")
        if a.equations and not p["native_math"]:
            p["errors"].append("no native Office math")
        p["text_objects"] = len(p.pop("labels"))
        images = p.pop("images")
        p["pictures"] = len(images)
        p["unique_pictures"] = len(set(images))
        p["linked_pictures"] = sum(v.startswith("link:") for v in images)
    return {"ok": not issues and not any(x["errors"] for x in pages), "file": str(a.file),
            "issues": issues, "pages": pages}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("--page", type=int, help="1-based. Default all")
    p.add_argument("--live-text", action="store_true", help="Require live text (for map plates); PDF means extractable text")
    p.add_argument("--native", action="store_true", help="Require live text + native geometry per page")
    p.add_argument("--connectors", action="store_true", help="Require native PPTX connectors")
    p.add_argument("--equations", action="store_true", help="Require Office math objects in PPTX")
    p.add_argument("--width-mm", type=float, help="Final width of whole PDF page when placed")
    p.add_argument("--strict-glyphs", action="store_true", help="Flag nonspace glyph ID 0 or replacement characters in PDF")
    p.add_argument("--min-pt", type=float, help="Required PDF font size, including subscripts")
    p.add_argument("--expect", action="append", default=[], help="Literal text in extracted labels")
    p.add_argument("--against", type=Path, help="Baseline for locks below")
    p.add_argument("--lock-text", action="store_true", help="Compare multiset of label strings")
    p.add_argument("--lock-images", action="store_true", help="Compare multiset of embedded image hashes")
    try:
        out = run(p.parse_args())
    except Exception as exc:
        print("%s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
