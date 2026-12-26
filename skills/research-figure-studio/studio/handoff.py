#!/usr/bin/env python3
"""Read a saved research-figure HTML as data. Never evaluate HTML or Python from a received file."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


def read_payload(path):
    path = Path(path)
    marker = '<script id="payload" type="application/json">'
    text = path.read_text(encoding="utf-8")
    if text.count(marker) != 1:
        raise ValueError("Expected one editor project. The older inspect.html is a read-only locator.")
    raw, end, _ = text.split(marker, 1)[1].partition("</script>")
    if not end or "<" in raw:
        raise ValueError("Invalid project data block")
    obj = json.loads(raw)
    doc = obj["doc"]
    ids = [node["id"] for node in doc["nodes"]]
    if any(not isinstance(k, str) or not re.fullmatch(r"[a-zA-Z][\w-]*", k, re.ASCII) for k in ids) or len(set(ids))!=len(ids):
        raise ValueError("Invalid or duplicate object ID")
    edits = obj.get("authorEdits", {})
    if not isinstance(edits,dict) or any(not isinstance(v,list) or any(not isinstance(a,str) for a in v) for v in edits.values()):
        raise ValueError("Expected a mapping from object IDs to changed fields")
    return obj


def samples(obj):
    resources = obj["resources"]["pictures"]
    exports = {}
    for node in obj["doc"]["nodes"]:
        if node.get("kind")!="image":
            continue
        # Assign file names locally. A received path must never control a write.
        key = node["file"]
        if key in exports:
            continue
        head, _, data = resources[key]["uri"].partition(",")
        ext = {"data:image/png;base64":"png","data:image/jpeg;base64":"jpg"}.get(head)
        if not ext:
            raise ValueError("Unexpected image type")
        buf = base64.b64decode(data, validate=True)
        if not buf.startswith(b"\x89PNG\r\n\x1a\n" if ext=="png" else b"\xff\xd8\xff"):
            raise ValueError("Image data does not match its type")
        name = f"assets/{sha256(buf).hexdigest()[:20]}.{ext}"
        exports[key]=(name,buf)
    return exports


def extract(obj, out):
    out=Path(out)
    # Check all data before creating a new project.
    assets=samples(obj)
    doc=json.loads(json.dumps(obj["doc"]))
    for node in doc["nodes"]:
        if node["kind"]=="image":
            node["file"]=assets[node["file"]][0]
    doc["authorEdits"]=obj.get("authorEdits",{})
    doc["sourceFamilies"]=obj["resources"]["families"]
    data=json.dumps(doc,ensure_ascii=False,indent=2,allow_nan=False)+"\n"
    out.mkdir(parents=True,exist_ok=False)
    if assets:
        (out/"assets").mkdir()
        for name,buf in dict(assets.values()).items():
            with (out/name).open("xb") as stream:
                stream.write(buf)
    with (out/"scene.json").open("x",encoding="utf-8") as stream:
        stream.write(data)
    return out/"scene.json"


def preserved(old,new):
    """Compare recorded field values, including single-cell changes and image contents."""
    missing=object()
    def values(obj):
        doc=obj["doc"]
        ns={n["id"]:dict(n) for n in doc["nodes"]}
        for node in ns.values():
            if node.get("kind")=="image":
                uri=obj["resources"]["pictures"][node["file"]]["uri"]
                node["file"]=sha256(uri.encode("ascii")).hexdigest()
        ns["$document"]={k:v for k,v in doc.items() if k!="nodes"}
        return ns
    left,right=values(old),values(new)
    shared=left.keys() & right.keys()
    def lookup(index,k,path):
        current=index.get(k,missing)
        if path in ("$added","$removed"):
            return current
        if path=="$order":
            return [p for p in index if p in shared].index(k) if k in shared else missing
        for key in path.split("."):
            if not isinstance(current,dict):
                return missing
            current=current.get(key,missing)
        return current
    # Saved DOM edits cover raw overrides. Pins may have been set before a single
    # property was touched, and a parent or shared role can move a protected child.
    history=old["doc"].get("journal",{})
    pins=history.get("pins",{})
    current_pins=new["doc"].get("journal",{}).get("pins",{})
    watch={}
    def merge(rows):
        if not isinstance(rows,dict):raise ValueError("Expected an object to field mapping")
        for k,paths in rows.items():
            if not isinstance(paths,list) or not all(isinstance(x,str) for x in paths):
                raise ValueError("Invalid retained property list")
            watch.setdefault(k,set()).update(paths)
    merge(old.get("authorEdits",{}));merge(pins)
    for row in history.get("rounds",[])[:24]:
        merge(row.get("what",{}))
    views={}
    def visual(obj,index,k,path):
        if k=="$document" or path.startswith("$"):return None
        key=path.split(".")[-1]
        if key not in {"*","x","y","w","h","dx","dy","color","fill","stroke","font","bold","italic","text","size","shadow"}:return None
        node=index.get(k)
        if not node or node.get("hidden"):return missing
        # Rendering is local data processing. No paths or project code are executed.
        if id(obj) not in views:
            import drawing
            views[id(obj)]=drawing.render_model(obj["doc"],obj["resources"]["faces"])["groups"]
        g=views[id(obj)].get(k)
        if not g:return missing
        parts=g["parts"];box=g["box"]
        if path.startswith("parts."):
            sub=path.split(".")[1]
            parts=[p for p in parts if p.get("part")==sub]
            if not parts:return missing
            box=parts[0]["box"]
        if key=="*":return [parts,box]
        if key in ("x","y","dx","dy","w","h"):
            a=0 if key in ("x","dx","w") else 1
            world=box[a+2]-box[a] if key in ("w","h") else (box[a]+box[a+2])/2
            return round(world,5)
        if key=="shadow":return [p.get("fill") for p in parts if p.get("part")=="shadow"]
        return [p.get(key) for p in parts]
    changes=[]
    for k,paths in watch.items():
        for path in sorted(paths):
            raw=(k in left)!=(k in right)
            if path=="*":
                raw=raw or left.get(k)!=right.get(k)
            elif path.endswith(".*"):
                raw=raw or lookup(left,k,path[:-2])!=lookup(right,k,path[:-2])
            else:
                raw=raw or lookup(left,k,path)!=lookup(right,k,path)
            pin_lost=path in pins.get(k,[]) and path not in current_pins.get(k,[])
            if raw or pin_lost or visual(old,left,k,path)!=visual(new,right,k,path):
                changes.append(k+"."+path)
    return changes


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path,help="HTML the author saved")
    p.add_argument("--out",type=Path,help="New extraction directory")
    p.add_argument("--check",type=Path,help="New HTML to compare against recorded author edits")
    p.add_argument("--allow",action="append",default=[],help="A requested exception such as solve.x")
    a=p.parse_args()
    obj=read_payload(a.source)
    print(len(obj["doc"]["nodes"]),"objects,",len(obj["resources"]["pictures"]),"images")
    print("Manually changed fields:",json.dumps(obj.get("authorEdits",{}),ensure_ascii=False))
    if a.out:
        print(extract(obj,a.out))
    if a.check:
        changes=preserved(obj,read_payload(a.check))
        print("Changed author fields:",changes)
        if set(changes)-set(a.allow):
            raise ValueError("Review these changes. Allow only requested fields.")
        print("All other recorded fields preserved.")


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,KeyError,TypeError,AttributeError) as exc:
        sys.exit(f"{type(exc).__name__}: {exc}")
