"""Portable approved style profiles. No manuscript passages or diagram objects."""
import argparse,json,re
from pathlib import Path

def check(data):
    if data.get("type")!="rfs-style-1":raise ValueError("Expected a studio .style.json")
    if not all(isinstance(data.get(k),str) and data[k].strip() and len(data[k])<=n for k,n in [("family",100),("name",50)]):
        raise ValueError("Provide a style name and family")
    profile=dict(type=data["type"],name=data["name"],family=data["family"],preference=str(data.get("preference",""))[:240])
    for g in ("colors","sizes"):
        if not isinstance(data.get(g),dict) or len(data[g])>160:raise ValueError("Check role map")
        target={}
        for k,v in data[g].items():
            if not re.fullmatch(r"[a-zA-Z0-9_\u3400-\u9fff .-]{1,60}",k) or k in ("__proto__","prototype","constructor"):continue
            if g=="colors":
                if not isinstance(v,str) or not re.fullmatch("#[0-9A-Fa-f]{6}",v):raise ValueError("Invalid color")
            elif type(v) not in (float,int) or not 2<=v<=120:raise ValueError("Invalid size")
            target[k]=v
        profile[g]=target
    return profile

def capture(payload,name,preference=""):
    d=payload["doc"]
    return check(dict(type="rfs-style-1",name=name,family=payload["resources"]["families"][int(d["font"][1:])],
                      colors=d["colors"],sizes=d["sizes"],preference=preference))

def apply(doc,style,families):
    p=check(style)
    changes=[]
    locked=[n for n in doc["nodes"] if n.get("locked") or n.get("protectStyle")]
    skip=set(doc.get("protectedRoles",[]))
    def guard(item):
        if isinstance(item,str):skip.add(item)
        if isinstance(item,dict):
            for val in item.values():guard(val)
        if isinstance(item,list):
            for val in item:guard(val)
    for node in locked:
        guard(node)
        if node["kind"]=="label" and "size" not in node:skip.add("body")
    if p["family"] in families and not any("font" not in n and n["kind"]=="label" for n in locked):
        key="f"+str(families.index(p["family"]))
        if doc["font"]!=key:
            changes.append(["font",doc["font"],key]);doc["font"]=key
    for g in ("colors","sizes"):
        for k,v in p[g].items():
            if k in doc[g] and k not in skip and doc[g][k]!=v:
                changes.append([g+"."+k,doc[g][k],v]);doc[g][k]=v
    return changes

if __name__=="__main__":
    from handoff import read_payload
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("editor",type=Path)
    parser.add_argument("--name",required=True)
    parser.add_argument("--preference",default="")
    parser.add_argument("--out",required=True,type=Path)
    a=parser.parse_args()
    result=capture(read_payload(a.editor),a.name,a.preference)
    with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2)
