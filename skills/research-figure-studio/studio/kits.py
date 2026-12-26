"""Use any editor component in a native Python scene, with fresh IDs and anchors."""
import argparse,json,math,re
from copy import deepcopy
from pathlib import Path
from illustrate import presets
from materials import place, ITEMS

def basic():
    records=json.loads(Path(__file__).with_name("basic.json").read_text(encoding="utf-8"))
    art=presets()
    for r in records:
        name,title,_,w,h=r["meta"]
        if name in art:
            r["nodes"]=[dict(id="base",kind="rect",x=w/2,y=h/2,w=w,h=h,fill="",alias=title,frameGroup=True,libraryType=name),
                        dict(id="base_drawing",kind="vector",x=0,y=0,parent="base",**art[name])]
    return records

def instantiate(name,key,x,y,width=None):
    if not re.fullmatch("[A-Za-z][A-Za-z0-9_-]*",key) or "--" in key or key in ("constructor","__proto__","toString"):
        raise ValueError("Choose a valid fresh ID")
    if not math.isfinite(x) or not math.isfinite(y) or (width is not None and not 0<width<10000):
        raise ValueError("Check kit geometry")
    if name in ITEMS:return [place(name,key,x,y,width=width)]
    record=next((r for r in basic() if r["meta"][0]==name),None)
    if not record:raise ValueError("Unknown editor component")
    nodes=deepcopy(record["nodes"])
    s=width/nodes[0]["w"] if width is not None else 1
    for n in nodes:
        for field in ("id","parent","a","b"):
            if field in n:n[field]=key+n[field][4:]
        if s==1:continue
        if n["kind"]=="grid":n.setdefault("step",1.7)
        if n.get("shadow"):n.setdefault("lift",[1.4,1.6])
        for field in ("x","y","w","h","arrow","lw","step","size","gap"):
            if field in n:
                v=n[field];n[field]=[u*s for u in v] if isinstance(v,list) else v*s
        for field in ("points","via"):
            if field in n:n[field]=[[a*s,b*s] for a,b in n[field]]
        if "lift" in n:n["lift"]=[v*s for v in n["lift"]]
    nodes[0].update(x=x,y=y)
    return nodes

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("name",choices=[r["meta"][0] for r in basic()]+list(ITEMS))
    p.add_argument("--id",default="example")
    p.add_argument("--at",nargs=2,type=float,default=[120,70])
    p.add_argument("--width",type=float)
    a=p.parse_args()
    print(json.dumps(instantiate(a.name,a.id,*a.at,width=a.width),ensure_ascii=False,indent=1,allow_nan=False))
