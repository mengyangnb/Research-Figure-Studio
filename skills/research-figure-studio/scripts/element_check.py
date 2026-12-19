#!/usr/bin/env python3
"""Locate a drawn object in Python, compare two exports, or check themes across figures."""
import argparse
from fnmatch import fnmatchcase
import json
from pathlib import Path
import sys


def read(file):
    data=json.loads(Path(file).read_text(encoding="utf-8"))
    if data.get("schema")!=1 or not data.get("objects"):
        raise ValueError("Expected a nonempty *.elements.json from draw.py")
    return data


def point(s):
    a,b=map(float,s.split(","))
    return a,b


def details(data):
    return {name:p for obj in data["objects"].values() for name,p in obj["parts"].items()}


def changes(old,new):
    a,b=details(old),details(new)
    result={k for k in set(a)|set(b) if a.get(k)!=b.get(k)}
    if old["canvas_pt"]!=new["canvas_pt"]:
        result.add("@canvas")
    if old["title"]!=new["title"]:
        result.add("@title")
    x,y=old["objects"],new["objects"]
    common=set(x)&set(y)
    if [k for k in x if k in common]!=[k for k in y if k in common]:
        result.add("@order")
    for k in common:
        if x[k]["kind"]=="image" and x[k]["spec"].get("source")!=y[k]["spec"].get("source"):
            result.add(k+"--source")
    return sorted(result)


def scope(changed,allowed):
    def covers(name,rule):
        return fnmatchcase(name,rule) or fnmatchcase(name.partition("--")[0],rule)
    unexpected=[x for x in changed if not any(covers(x,rule) for rule in allowed)]
    untouched=[rule for rule in allowed if not any(covers(x,rule) for x in changed)]
    return unexpected,untouched


def main(args):
    data=read(args.index)
    objects=data["objects"]
    total=len(details(data))
    print(f"{len(objects)} groups, {total} parts, {data['canvas_pt']} pt")
    fail=False
    if args.pick is not None or args.find:
        hits=0
        xy=point(args.pick) if args.pick else None
        if args.pixels:
            if not xy:
                raise ValueError("--pixels requires --pick")
            width,height=point(args.pixels)
            W,H=data["canvas_pt"]
            if min(width,height)<=0 or abs(width*H/(height*W)-1)>.02:
                raise ValueError("Use the dimensions of the complete, uncropped preview")
            xy=(xy[0]*W/width,xy[1]*H/height)
        for name,obj in reversed(list(objects.items())):
            chosen=[]
            for uid,p in obj["parts"].items():
                l,t,r,b=p["bounds"]
                if xy and not (l<=xy[0]<=r and t<=xy[1]<=b):
                    continue
                text=obj["spec"].get("text","")
                if args.find and args.find.casefold() not in (uid+" "+text+" "+p.get("text","")).casefold():
                    continue
                chosen.append(uid)
            if chosen:
                hits+=1
                source=" -> ".join([obj["source"]]+obj["edits"])
                print(f"{name}  {source}  {obj['kind']}  {obj['spec'].get('text','')}")
                print("  "+", ".join(chosen[:12])+(" ..." if len(chosen)>12 else ""))
        if not hits:
            print("No matching parts. Picks use bounding boxes. Try --find on a parent name.")
            fail=True
    if args.theme:
        other=read(args.theme)
        for section in ("colors","sizes_pt","fonts"):
            a,b=data[section],other[section]
            for key in sorted((set(a)|set(b)) if args.exact_theme else (set(a)&set(b))):
                if a.get(key)!=b.get(key):
                    print("Theme drift:",section,key)
                    fail=True
            if section!="fonts" and (a or b) and not set(a)&set(b):
                print("No shared roles to compare in",section)
                fail=True
        if not fail:
            print("Theme matches on checked roles")
    if args.against:
        changed=changes(read(args.against),data)
        print(f"{len(changed)} changed parts:",", ".join(changed[:50]),"..." if len(changed)>50 else "")
        unexpected,untouched=scope(changed,args.allow)
        if unexpected:
            print("Out of scope:",", ".join(unexpected[:30]))
            fail=True
        if untouched:
            print("No visible change:",", ".join(untouched))
            fail=True
    elif args.allow:
        raise ValueError("--allow requires --against")
    return 1 if fail else 0


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index",type=Path)
    parser.add_argument("--find",help="Text or identifier, case-insensitive")
    parser.add_argument("--pick",help="x,y in print points, or preview pixels with --pixels")
    parser.add_argument("--pixels",help="width,height of the entire preview")
    parser.add_argument("--against",type=Path,help="Previous index. Requires no changes unless allowed")
    parser.add_argument("--allow",action="append",default=[],help="Changed group/part or quoted glob. Each rule must match")
    parser.add_argument("--theme",type=Path,help="Other figure from this paper. Check shared style roles")
    parser.add_argument("--exact-theme",action="store_true",help="Also flag missing theme roles")
    try:
        sys.exit(main(parser.parse_args()))
    except Exception as exc:
        sys.exit(f"{type(exc).__name__}: {exc}")
