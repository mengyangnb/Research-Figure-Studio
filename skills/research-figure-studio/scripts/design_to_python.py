#!/usr/bin/env python3
"""Turn measured draft objects into a standalone editable Python drawing. Never embeds the draft."""
import argparse
from hashlib import sha256
from pathlib import Path
from pprint import pformat
import json
import os
import re
import shutil
import sys
import tempfile
from PIL import Image

HERE=Path(__file__).resolve().parent
RUNNER='''
    adjust(f)
    return f


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--out", type=Path, required=True, help="Fresh output stem, e.g. review/figure")
    parser.add_argument("--pptx", action="store_true", help="Also export native slide objects")
    parser.add_argument("--dpi", type=int, default=360)
    parser.add_argument("--inspect", action="store_true", help="Offline point-and-click element locator")
    parser.add_argument("--initial", help="Initially selected group or part in the locator")
    args = parser.parse_args()
    if not 36 <= args.dpi <= 2400:
        parser.error("--dpi must be in the range 36..2400")
    for output in compose().save(args.out, pptx=args.pptx, dpi=args.dpi):
        print(output)
    if args.inspect:
        from locator import build
        html = Path(str(args.out) + ".inspect.html")
        build(str(args.out) + ".elements.json", html, args.initial)
        print(html)
'''
EDITS='''"""Keep requested local changes here. Use IDs from draw.py or *.elements.json."""


def adjust(f):
    # f.move("node_id", dx=2, dy=-1)                  # points, y grows downward
    # f.align("label_id", "icon_id", axis="x")        # keep this relation
    # f.edit("label_id", text="New name", size=8.5)
    # f.edit("matrix_id--r2c3", fill="#CE763A")       # one cell, indices from 1
    # f.edit("formula_id--sub1", size=7, dy=0.3)      # one subscript
    pass
'''
MODULE_HEADER='''from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "lib"))
from microfigure import Figure
from theme import COLORS, SIZES, FONTS
from edits import adjust
'''


def reject_duplicates(items):
    d={}
    for k,v in items:
        if k in d:
            raise ValueError("Duplicate JSON key: "+k)
        d[k]=v
    return d


def signature(file):
    return sha256(Path(file).read_bytes()).hexdigest()


def generate(plan,draft,out):
    import math
    plan,draft,out=(Path(x).absolute() for x in (plan,draft,out))
    if out.exists() or out.is_symlink():
        raise FileExistsError("Use a new project directory: "+str(out))
    directory=plan.resolve().parent
    raw=json.loads(plan.read_text(encoding="utf-8-sig"),object_pairs_hook=reject_duplicates,
                   parse_constant=lambda x: (_ for _ in ()).throw(ValueError("Invalid number "+x)))
    extra=set(raw)-{"title","canvas_px","width_mm","colors","sizes_pt","nodes","links","draft_sha256"}
    if extra:
        raise ValueError("Unknown plan fields: "+repr(sorted(extra)))
    width,height=raw["canvas_px"]
    sig=signature(draft)
    if raw.get("draft_sha256",sig)!=sig:
        raise ValueError("Draft hash differs from the annotated version")
    with Image.open(draft) as im:
        if im.size!=(width,height):
            raise ValueError(f"Draft is {im.size} px, annotation canvas is {(width,height)}")
        im.verify()
    width_pt=float(raw["width_mm"])*72/25.4
    if not math.isfinite(width_pt) or width_pt<=0:
        raise ValueError("Enter a positive final width in mm")
    scale=width_pt/width
    def measure(v):
        return round(float(v)*scale,5)
    def pair(v):
        u,w=v
        return (measure(u),measure(w))
    title,colors,sizes=raw["title"],raw["colors"],raw["sizes_pt"]
    if not isinstance(title,str) or not title.strip() or not isinstance(colors,dict) or not isinstance(sizes,dict):
        raise ValueError("Supply a title and theme dictionaries")
    if not all(re.fullmatch("#[0-9a-fA-F]{6}",str(v)) for v in colors.values()):
        raise ValueError("Colors must be #RRGGBB")
    if not all(isinstance(v,(float,int)) and 0<v<1000 for v in sizes.values()):
        raise ValueError("Use positive sizes in print points")
    theme=('# Shared print tokens. Override a single object in edits.py.\n'
           'COLORS = '+pformat(colors,sort_dicts=False,width=52)+'\n\n'
           'SIZES = '+pformat(sizes,sort_dicts=False,width=52)+'\n\n'
           '# Optional TrueType paths [regular, bold, italic, bold italic]. Empty selects a local serif family.\n'
           'FONTS = []\n')
    lines=['# Primary editable drawing. Coordinates in print points. No draft needed at runtime.',
           '# Draft SHA256 '+sig,MODULE_HEADER,'TITLE = '+repr(title),'','',
           'def compose():',f'    f = Figure({measure(width)!r}, {measure(height)!r}, TITLE, COLORS, SIZES, ROOT, FONTS)']
    from microfigure import Figure
    geometry=Figure(measure(width),measure(height),title,colors,sizes,root=directory)
    names=set()
    images={}
    def emit(method,args,opts):
        # Keep declarations readable and avoid any interpretation of user strings as Python.
        from keyword import iskeyword
        for k in opts:
            if not k.isascii() or not k.isidentifier() or iskeyword(k):
                raise ValueError("Invalid property "+repr(k))
        suffix=[f"{k}={v!r}" for k,v in opts.items()]
        expr=f"    f.{method}("+", ".join([repr(q) for q in args]+suffix)+")"
        lines.append(expr)
    for spec in raw["nodes"]:
        d=dict(spec)
        name,kind=d.pop("id"),d.pop("kind")
        if "box" in d:
            if "at" in d or "offset" in d or "parent" in d or kind in {"label","path"}:
                raise ValueError("Use box only for unanchored shapes")
            x0,y0,x1,y1=d.pop("box")
            d["at"]=[(x0+x1)/2,(y0+y1)/2]
            d["w"],d["h"]=x1-x0,y1-y0
        pos=pair(d.pop("offset" if "parent" in d else "at"))
        for key in ("w","h","max_w"):
            if key in d:
                d[key]=measure(d[key])
        if "points" in d:
            d["points"]=[pair(point) for point in d["points"]]
        if kind=="image":
            rel=Path(d["file"])
            file=(directory/rel).resolve()
            if rel.is_absolute() or not file.is_relative_to(directory) or not file.is_file():
                raise ValueError("An asset must be a file inside the design directory")
            if file.suffix.lower() not in (".jpg",".jpeg",".png"):
                raise ValueError("Use PNG/JPEG samples")
            if signature(file)==sig:
                raise ValueError("The draft cannot be inserted as an object")
            if d["w"]*d["h"]>.82*measure(width)*measure(height):
                raise ValueError("A full-page bitmap cannot serve as an editable drawing")
            images[file]="assets/"+signature(file)[:20]+file.suffix.lower()
        geometry.add(name,kind,*pos,**d)
        if kind=="image":
            d["file"]=images[file]
        emit("add",(name,kind,*pos),d)
        names.add(kind)
    if "label" not in names or not names-{"label","image"}:
        raise ValueError("Need live labels and independent non-image objects")
    lines.append('')
    for spec in raw.get("links",[]):
        d=dict(spec)
        args=tuple(d.pop(k) for k in ("id","a","b"))
        if "via" in d:
            d["via"]=[pair(point) for point in d["via"]]
        geometry.link(*args,**d)
        emit("link",args,d)
    lines.append(RUNNER)
    draw='\n'.join(lines)
    compile(draw,'draw.py','exec')
    compile(theme,'theme.py','exec')
    # Leave typography/fine layout to Python. The project should survive an initial failed fit.
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        project=Path(tmp)/'project'
        (project/'lib').mkdir(parents=True)
        for filename in ("microfigure.py","paper_scene.py","slide_scene.py","element_check.py","locator.py"):
            shutil.copyfile(HERE/filename,project/"lib"/filename)
        for original,rel in images.items():
            (project/rel).parent.mkdir(exist_ok=True)
            shutil.copyfile(original,project/rel)
        for file,contents in (("draw.py",draw),("edits.py",EDITS),("theme.py",theme),
                              ("requirements.txt","reportlab>=3.6\nPyMuPDF>=1.21\nPillow>=9\npython-pptx>=0.6.22\n")):
            (project/file).write_text(contents,encoding="utf-8")
        if out.exists() or out.is_symlink():
            raise FileExistsError(str(out))
        os.rename(project,out)
    return len(geometry.nodes),len(images)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",type=Path,help="Annotated object plan in draft pixels")
    parser.add_argument("--draft",type=Path,required=True,help="Original visual draft PNG or JPEG")
    parser.add_argument("--out",type=Path,required=True,help="New project directory")
    args=parser.parse_args()
    try:
        count,assets=generate(args.plan,args.draft,args.out)
        print(f"{count} editable groups, {assets} image assets. Next: {args.out}/draw.py --out NEW_STEM")
    except Exception as e:
        sys.exit(f"{type(e).__name__}: {e}")
