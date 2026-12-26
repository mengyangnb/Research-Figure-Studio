#!/usr/bin/env python3
"""Generate a self-contained figure editor, directly from a drawing spec or a research-figure index."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys

# Redirected Windows stdout can use a legacy codepage even for Unicode project names.
if __name__=="__main__" and sys.platform=="win32" and hasattr(sys.stdout,"reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
import zlib
from fontpack import make_fonts
from drawing import render_model, as_svg, as_pdf
import drawing
drawing.unpack=lambda x:base64.b64decode(x).decode("latin1")

ROOT=Path(__file__).resolve().parent
BANNER='__STUDIO_PAYLOAD__'
NAME=re.compile(r'^[A-Za-z][A-Za-z0-9_-]*$')


def read(path):
    return Path(path).read_text(encoding="utf-8")


def encode(data):
    return base64.b64encode(data).decode("ascii")


def embed(input_bytes):
    from PIL import Image
    with Image.open(BytesIO(input_bytes)) as im:
        if im.format not in ("PNG","JPEG") or im.width*im.height>50000000:
            raise ValueError("Use a normal PNG or JPEG image")
        if im.getexif().get(274,1)!=1:
            raise ValueError("Check image orientation before use")
        item=dict(w=im.width,h=im.height,uri="data:"+Image.MIME[im.format]+";base64,"+encode(input_bytes),
                  rgb=encode(zlib.compress(im.convert("RGB").tobytes(),8)))
        if 'A' in im.getbands() or 'transparency' in im.info:
            item["alpha"]=encode(zlib.compress(im.convert("RGBA").getchannel("A").tobytes(),8))
        return item


def unpack_index(index, folder):
    entries=index["objects"]
    nodes=[]
    for key,g in entries.items():
        node=dict(id=key,kind=g["kind"],**g["spec"])
        if g.get("align"):node["align_to"]=g["align"]
        if g.get("overrides"):node["parts"]=g["overrides"]
        nodes.append(node)
    return dict(width=index["canvas_pt"][0],height=index["canvas_pt"][1],colors=index["colors"],
                sizes=index["sizes_pt"],font="f0",title=index["title"],nodes=nodes)


def recover_overrides(doc,source,fonts):
    # Earlier index versions omitted part overrides. Compare to the drawn objects.
    groups=render_model(doc,fonts)["groups"]
    for d in doc["nodes"]:
        key=d["id"]
        data=source["objects"][key]
        if d.get("parts") or d["kind"] in ("link","path","image"):continue
        for p in groups[key]["parts"]:
            before=data["parts"].get(key+"--"+p["part"])
            if not before: continue
            fields=("color","text","size","italic","bold") if p["kind"]=="text" else ("stroke","lw","fill")
            over={}
            for field in fields:
                a,b=before.get(field),p.get(field)
                if (a or b) and a!=b:over[field]=a
            if over:
                d.setdefault("parts",{})[p["part"]]=over
    groups=render_model(doc,fonts)["groups"]
    for d in doc["nodes"]:
        if d["kind"] in ("path","link","image"):continue
        for p in groups[d["id"]]["parts"]:
            raw=source["objects"][d["id"]]["parts"].get(d["id"]+"--"+p["part"])
            if not raw or "x" not in p or (p["kind"]=="text" and p["text"]!=raw["text"]):continue
            for field in ("x","y"):
                delta=(raw["bounds"][0 if field=="x" else 1]-p["box"][0 if field=="x" else 1])
                if .001<abs(delta)<20:
                    part=d.setdefault("parts",{}).setdefault(p["part"],{})
                    part["d"+field]=part.get("d"+field,0)+delta


def safe_json(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')


def template():
    from codex_bridge import FIELDS,CHOICES,RANGE,BOOLS,COLORS
    rules=dict(fields=FIELDS,choices=CHOICES,ranges=RANGE,bools=sorted(BOOLS),colors=sorted(COLORS))
    from kits import basic
    from materials import catalogue
    readings={k:{f:r[f] for f in ('label','lesson','watch','recipes')}
              for k,r in json.loads(read(ROOT/'readings.json')).items()}
    src=read(ROOT/'frame.html')
    core=read(ROOT/'drawing.py')
    compiled=read(ROOT/'drawing.js')
    if not compiled.startswith("// "+sha256(core.encode()).hexdigest()+"\n"):
        raise ValueError("Recompile drawing.py with compile_core.py before distribution")
    licenses="\n".join(read(ROOT/k) for k in ("PSCRIPT-LICENSE.txt","LUCIDE-LICENSE.txt"))
    for marker,payload in [('STYLE',read(ROOT/'style.css')+"\n"+read(ROOT/'studio.css')+"\n"+read(ROOT/'features.css')),('COREPY',core),
                           ('PY_RUNTIME',read(ROOT/'standalone.py')),
                           ('APP','const PATCH_RULES='+safe_json(rules)+', STUDIO_ATLAS='+safe_json(json.loads(read(ROOT/'atlas.json')))+', FIGURE_READINGS='+safe_json(readings)+', FIGURE_DESIGNS='+safe_json(json.loads(read(ROOT/'designs.json')))+', DL_MATERIALS='+safe_json(catalogue())+', BASIC_KITS='+safe_json(basic())+';\n'+'\n'.join(read(ROOT/k) for k in ['state.js','panel.js','interact.js','compose.js','library.js','overview.js','publish.js','ledger.js','ink.js','witness.js','trace.js','editions.js','figure_ai.js','features.js','evidence.js','inspector.js','styles.js','talk.js','export.js'])),
                           ('ICONS',read(ROOT/'icons.json')),('COREJS','/*\n'+licenses+'\n*/\n'+compiled)]:
        if "</script" in payload.lower():raise ValueError("Unsafe script end in "+marker)
        src=src.replace('/*{'+marker+'}*/',payload)
    if src.count(BANNER)!=1:raise ValueError("Bad template marker")
    return src


def python_source(doc,resources,changes,frame):
    """Export the same document structure used by the editor's .py button."""
    def pack_as_lines(s):
        return "(\n"+"\n".join("    "+repr(s[i:i+512]) for i in range(0,len(s),512))+"\n)"
    start=[
        "#!/usr/bin/env python3",
        "# -*- coding: utf-8 -*-",
        '"""独立框架图。使用 Python 3.9+ 标准库，运行时加 --editor 可重新生成编辑页。"""',
        "",
        "def build_figure():",
        "    return {",
        *["        "+repr(k)+": "+repr(v)+"," for k,v in doc.items() if k!="nodes"],
        "        'nodes': [",
        *["            "+repr(n)+"," for n in doc["nodes"]],
        "        ]",
        "    }", "", "",
        "def adjust(doc):",
        '    """可在这里按稳定 ID 调整图元，坐标单位为印刷点。"""',
        '    obj = {d["id"]: d for d in doc["nodes"]}',
    ]
    example=next((d for d in doc["nodes"] if d["kind"]=="label"),None)
    if example:
        start.append("    # obj["+repr(example["id"])+"]['size'] = 10")
    start.extend(["",read(ROOT/"drawing.py"),read(ROOT/"standalone.py"),
                  "AUTHOR_EDITS = "+repr(changes),
                  "# Embedded assets and editor template. Leave this section unchanged.",
                  "RESOURCES = json.loads"+pack_as_lines(safe_json(resources)),
                  "EDITOR_TEMPLATE = "+pack_as_lines(encode(frame.encode("utf-8"))),
                  'if __name__ == "__main__":', "    main()",""])
    return "\n".join(start)


def remap_families(doc,previous,available,allow):
    # Fonts in scene documents use f0, f1, f2. Match these slots by family name on a new machine.
    for elem in [doc]+[v for n in doc["nodes"] for v in [n,*n.get("parts",{}).values()]]:
        slot=elem.get("font")
        if slot is None:
            continue
        if not re.fullmatch(r"f[0-9]+",slot):
            raise ValueError("Invalid font slot: "+slot)
        n=int(slot[1:])
        if not previous and n<len(available):
            continue
        name=previous[n] if n<len(previous) else slot
        if name in available:
            elem["font"]="f"+str(available.index(name))
        elif allow:
            elem["font"]="f0"
            print("Check substituted font:",name,"=>",available[0])
        else:
            raise ValueError("Provide the original font family or approve substitution: "+name)


def build(args):
    source=json.loads(read(args.source))
    indexed="objects" in source
    doc=unpack_index(source,args.source.parent) if indexed else source
    doc.setdefault("font","f0")
    doc.setdefault("sizes",{}).setdefault("body",9)
    doc.setdefault("colors",{})
    doc.setdefault("title","论文框架图")
    doc["name"]=args.name or doc.get("name") or args.source.name.split('.')[0]
    if getattr(args,"paper",None):
        from paper import manuscript
        rules=json.loads(read(args.bindings)) if args.bindings else None
        doc["manuscript"]=manuscript(doc,args.paper,rules)
        from evidence import bind
        checks=bind(doc,getattr(args,"code_root",None),getattr(args,"code_excerpts",False))
        missing=[r["name"] for r in checks if not r["excerpt"]]
        print("Manuscript excerpts",len(checks)-len(missing),"of",len(checks))
        for name in missing:print("Unlocated manuscript reference:",name)
    elif getattr(args,"bindings",None):
        raise ValueError("Provide --paper with --bindings")
    if getattr(args,"overview",None):
        doc["overview"]=json.loads(read(args.overview))
    if "overview" in doc:
        from paper import validate_overview
        validate_overview(doc,strict=bool(getattr(args,"overview",None)))
    if getattr(args,"single_layout",None):
        from paper import add_layout
        add_layout(doc,json.loads(read(args.single_layout)))
    if getattr(args,"talk",None):
        doc["talk"]=json.loads(read(args.talk))
        available={n["id"] for n in doc["nodes"] if not n.get("hidden")}
        seen=set()
        if not isinstance(doc["talk"],list) or not 1<=len(doc["talk"])<=24:raise ValueError("Provide 1 to 24 talk steps")
        for step in doc["talk"]:
            if not isinstance(step.get("title"),str) or not isinstance(step.get("note",""),str) or not isinstance(step.get("ids"),list) or not step["ids"]:
                raise ValueError("Give every step a title, optional public note and visible IDs")
            for k in step["ids"]:
                if k in seen or k not in available:raise ValueError("Duplicate, unknown or hidden talk ID: "+k)
                seen.add(k)
    if getattr(args,"designs",None):
        suggestions=json.loads(read(args.designs))["designs"]
        keys={r["id"] for r in json.loads(read(ROOT/"designs.json"))}
        doc["designs"]=[r["id"] for r in suggestions if r["id"] in keys][:6]
    ids=set()
    pictures={}
    path=args.root or args.source.parent
    if indexed and not args.root and not (path/"assets").exists() and (path.parent/"assets").exists():
        path=path.parent
    if not doc["nodes"] and (indexed or not getattr(args,"empty",False)):
        raise ValueError("The project has no objects. Use --empty for a blank editor.")
    for d in doc["nodes"]:
        key=d["id"]
        if not NAME.fullmatch(key) or "--" in key or key in ids or key in ("constructor","toString","hasOwnProperty"):
            raise ValueError("Use unique non-reserved IDs: "+key)
        ids.add(key)
        if d["kind"]=="image":
            file=(path/d["file"]).resolve()
            if Path(d["file"]).is_absolute() or not file.is_relative_to(path.resolve()) or not d.get("source"):
                raise ValueError("Give a project-local image with its source.")
            b=file.read_bytes()
            if indexed:
                checksum=source["objects"][key]["parts"][key+"--pixels"]["sha256"]
                if sha256(b).hexdigest()!=checksum:raise ValueError("Sample mismatch: "+key)
            sample=embed(b)
            if abs((d["w"]/d["h"])/(sample["w"]/sample["h"])-1)>.002:
                raise ValueError("Match image aspect ratio: "+key)
            pictures[d["file"]]=sample
    if args.select and args.select not in ids:raise ValueError("No such object: "+args.select)
    if args.select:doc["start"]=args.select
    text="".join(a.get('text','') for d in doc["nodes"] for a in [d,*d.get("parts",{}).values()])
    config=json.loads(read(args.font_config)) if args.font_config else {}
    resources=make_fonts(text,config.get('families'),config.get('chinese'))
    resources["pictures"]=pictures
    fonts=resources["faces"]
    remap_families(doc,doc.pop("sourceFamilies",[]),resources["families"],args.allow_substitute)
    if indexed:
        face=source["fonts"]["0"]["family"]
        if face in resources["families"]:doc["font"]="f"+str(resources["families"].index(face))
        elif not args.allow_substitute:raise ValueError(f"Missing original face {face}. Supply --font-config or --allow-substitute.")
        if face==fonts[doc["font"]+"0"]["family"]: recover_overrides(doc,source,fonts)
    if getattr(args,"style",None):
        from stylebook import apply
        snapshot=set(map(tuple,drawing.layout_review(doc,render_model(doc,fonts))))
        changes_style=apply(doc,json.loads(read(args.style)),resources["families"])
        introduced=[t for t in drawing.layout_review(doc,render_model(doc,fonts)) if tuple(t) not in snapshot]
        if introduced:raise ValueError("Style introduces layout warnings. Review in the editor: "+str(introduced[:4]))
        print("Applied style fields:",[v[0] for v in changes_style])
    if getattr(args,"plans",None):
        from editions import propose
        profile=json.loads(read(args.profile)) if getattr(args,"profile",None) else None
        plan=json.loads(read(args.plans))
        propose(doc,fonts,plan,profile)
    from preflight import validate as check_evidence
    check_evidence(doc,getattr(args,"strict_evidence",False))
    scene=render_model(doc,fonts)
    notices=drawing.layout_review(doc,scene)
    for target,missing_inputs in drawing.operator_inputs(doc).items():
        print("Check inputs",target,"needs a direct arrow from",", ".join(missing_inputs))
    for key,kind,ref,field,delta in drawing.inspector_read(doc,scene)+drawing.inspect_connections(doc,scene):
        tip={"inward":"An edge folds into its own socket. Review the port side, not the flow direction.",
             "basis":"Specify the comparison baseline and its time or group.",
             "operand":"A variable in the formula may have no visible input path. Check the source.",
             "corridor":"Shorten an interposed sentence or move it into the caption.",
             "operator":"Different operations share a single port. Check the math.",
             "converge":"Different dashed feeds share a port. Check alternative operations."}.get(kind,"")
        print("Suggest",key,kind,ref,field,round(delta,3),tip)
    for key,warning,detail in notices:
        if warning in ("glyph","anchor"):raise ValueError(f"{key}: {warning} {detail}. Supply fonts or repair links.")
        print("Check",key,warning,detail)
    if notices and getattr(args,"strict_layout",False):
        raise ValueError("Review the reported layout issues before publishing")
    if getattr(args,"single_layout",None):
        from paper import alternate
        other=alternate(doc)
        alternate_notices=drawing.layout_review(other,render_model(other,fonts))
        for key,warning,detail in alternate_notices:
            if warning in ("glyph","anchor"):raise ValueError(f"Alternate layout {key}: {warning} {detail}")
            print("Alternate layout",key,warning,detail)
        if alternate_notices and getattr(args,"strict_layout",False):
            raise ValueError("Review the alternate layout before publishing")
    if indexed:
        shifts=[(round(max(abs(x-y) for x,y in zip(g["box"],source["objects"][k]["bounds"])),4),k) for k,g in scene["groups"].items()]
        delta,key=max(shifts)
        print("Maximum bounds change",delta,"pt",key)
        if delta>.05 and not args.allow_substitute: raise ValueError("Source geometry mismatch. Check font and part overrides.")
    changes=doc.pop("authorEdits",{})
    if not isinstance(changes,dict) or any(not isinstance(v,list) or not all(isinstance(k,str) for k in v) for v in changes.values()):
        raise ValueError("Invalid authorEdits change log")
    frame=template()
    html=frame.replace(BANNER,safe_json(dict(doc=doc,resources=resources,authorEdits=changes)))
    if args.out.suffix.lower()!=".html":
        raise ValueError("Choose an .html file name")
    outputs={args.out:html.encode("utf-8")}
    if args.proof:
        outputs[args.out.with_suffix(".svg")]=as_svg(doc,scene,fonts,pictures).encode("utf-8")
        outputs[args.out.with_suffix(".pdf")]=as_pdf(doc,scene,fonts,pictures).encode("latin1")
        outputs[args.out.with_suffix(".py")]=python_source(doc,resources,changes,frame).encode("utf-8")
    launcher=getattr(args,"launcher",None)
    if launcher:
        if launcher.suffix not in (".command",".cmd",".sh",".py"):raise ValueError("Use .command, .cmd, .sh or .py")
        if launcher.with_suffix(".py").exists() or launcher.with_suffix(".py")==args.out.with_suffix(".py"):
            if launcher.suffix!=".command":raise FileExistsError("Choose a separate launcher stem such as StartStudio")
        if launcher.exists() or launcher.is_symlink():raise FileExistsError("Use a fresh launcher filename")
    for target in outputs:
        if target.exists() or target.is_symlink():
            raise FileExistsError("Use a fresh name: "+str(target))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    for target,content in outputs.items():
        with target.open("xb") as f:
            f.write(content)
    if launcher:
        from live import bundle
        bundle([[doc["name"],safe_json(dict(doc=doc,resources=resources,authorEdits=changes))]],frame,launcher)
    print(len(ids),"groups,",sum(len(g["parts"]) for g in scene["groups"].values()),"parts,",args.out)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path,help="*.elements.json or standalone named scene")
    p.add_argument("--empty",action="store_true",help="Allow an empty native scene as a deliberate scratchpad")
    p.add_argument("--root",type=Path,help="Project root for real samples")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--name")
    p.add_argument("--launcher",type=Path,help="Create a launcher (.command, .cmd, .sh, .py). Keep the companion Python file.")
    p.add_argument("--paper",type=Path,help="Local .tex, .txt, .md, .docx or .pdf for a consistency panel")
    p.add_argument("--overview",type=Path,help="Optional local caption, heading IDs and comparison groups for thumbnail review")
    p.add_argument("--bindings",type=Path,help="JSON list mapping object IDs to manuscript evidence")
    p.add_argument("--code-root",type=Path,help="Approved local folder for code references in --bindings")
    p.add_argument("--code-excerpts",action="store_true",help="Embed short code excerpts in editable HTML / Python (private)")
    p.add_argument("--style",type=Path,help="Apply a local approved .style.json, same roles only")
    p.add_argument("--talk",type=Path,help="JSON presentation steps with title, ids and optional public note")
    p.add_argument("--designs",type=Path,help="discover.py results.json, only design IDs will be embedded")
    p.add_argument("--single-layout",type=Path,help="Optional narrow-column geometry profile")
    p.add_argument("--plans",type=Path,help="Compare three native compositions using named blocks")
    p.add_argument("--profile",type=Path,help="Local reference profile.json from scripts/atlas.py learn")
    p.add_argument("--strict-evidence",action="store_true",help="Require explicit and matched manuscript bindings at both print widths")
    p.add_argument("--strict-layout",action="store_true",help="Fail on any layout notice after reporting it")
    p.add_argument("--proof",action="store_true",help="Also emit stand-alone .py, live-text .svg and .pdf")
    p.add_argument("--select",help="Initial selection in the UI")
    p.add_argument("--font-config",type=Path,help="Optional JSON with families and chinese face")
    p.add_argument("--allow-substitute",action="store_true",help="Review substitutions and check the proof before publication")
    try:build(p.parse_args())
    except Exception as exc:sys.exit(f"{type(exc).__name__}: {exc}")
