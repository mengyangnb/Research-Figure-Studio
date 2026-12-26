"""Compact, local manuscript evidence. Never put the whole paper into an editing prompt."""
from hashlib import sha256
from pathlib import Path
import re
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile


def read_sections(path):
    path=Path(path)
    suffix=path.suffix.lower()
    if suffix==".pdf":
        import fitz
        with fitz.open(path) as doc:
            return [("第 "+str(i+1)+" 页",p.get_text()) for i,p in enumerate(doc)]
    if suffix==".docx":
        with ZipFile(path) as z:
            root=ET.fromstring(z.read("word/document.xml"))
        ns="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        return [("第 "+str(i+1)+" 段","".join(v.text or "" for v in p.iter(ns+"t")))
                for i,p in enumerate(root.iter(ns+"p"))]
    if suffix not in (".txt",".tex",".md"):raise ValueError("Expected .pdf, .docx, .tex, .txt or .md")
    out=[]
    for j,line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(),1):
        if suffix==".tex":line=re.split(r"(?<!\\)%",line)[0]
        out.append(("第 "+str(j)+" 行",line))
    return out


def norm(s):
    return re.sub(r"[\s{}$*]","",s.replace("\\Omega","Ω").replace("\\to","→").replace("\\rightarrow","→")
                  .replace("\\Delta","Δ").replace("\\mathbf","").replace("−","-").replace("–","-").replace(",",""))


def join_wrapped(raw):
    return re.sub(r"(?<=[a-z])-\s*\n(?=[a-z])","",raw)


def clip(raw,needle):
    # Return context around the actual normalized match, even when the first
    # word or symbol occurs many times on a page of PDF text.
    i=raw.find(needle)
    end=i+len(needle)
    if i<0:
        key=norm(needle)
        if key not in norm(raw):raw=join_wrapped(raw)
        j=norm(raw).find(key)
        if j<0 or not key:return ""
        count=0
        for m in re.finditer(r"\\(?:Omega|rightarrow|to|Delta|mathbf)|.",raw,re.S):
            count+=len(norm(m.group()))
            if i<0 and count>j:i=m.start()
            if count>=j+len(key):end=m.end();break
    l=max(0,i-35);r=min(len(raw),end+64)
    return ("…" if l else "")+raw[l:r].replace("\n"," ").strip()+("…" if r<len(raw) else "")


def manuscript(doc,path,bindings=None):
    entries=read_sections(path)
    normalized=[(loc,s,norm(s),norm(join_wrapped(s))) for loc,s in entries]
    labels={v["id"]:v for v in doc["nodes"]}
    output={"source":Path(path).name,"sha256":sha256(Path(path).read_bytes()).hexdigest(),"checks":[]}
    rules=bindings or []
    if not rules:
        # Literal mentions are a weak signal. Semantic rules need an author/agent mapping.
        seen=set()
        for n in doc["nodes"]:
            if n["kind"]!="label":continue
            for token in re.findall(r"(?<!\w)[A-Z][A-Z0-9]{2,}\b|\b\d{1,3}(?:,\d{3})+\b|(?<!\d)\d{3,}(?!\d)",n["text"]):
                if token in seen:continue
                seen.add(token)
                rules.append({"name":token,"ids":[n["id"]],"require":[token],"evidence":token,"mode":"mention"})
    for rule in rules:
        r=dict(rule);ids=r["ids"]
        if len(ids)<1 or any(v not in labels for v in ids):raise ValueError("Manuscript reference to unknown object: "+str(ids))
        if "directed" in r and (type(r["directed"]) is not bool or "edge" not in r):
            raise ValueError("Use directed: true/false only with edge")
        if "edge" in r and (not isinstance(r["edge"],list) or len(r["edge"])!=2 or
                            any(not isinstance(k,str) or k not in labels for k in r["edge"]) or
                            len(ids)!=1 or labels[ids[0]]["kind"]!="link"):
            raise ValueError("Each edge needs one link and two object IDs")
        if "inputs" in r:
            incoming=r["inputs"]
            if ("edge" in r or len(ids)!=1 or labels[ids[0]]["kind"]=="link" or
                    not isinstance(incoming,list) or not incoming or
                    any(not isinstance(x,str) or x not in labels or x==ids[0] or labels[x]["kind"]=="link" for x in incoming)
                    or len(incoming)!=len(set(incoming))):
                raise ValueError("Use a single consumer and a list of distinct direct inputs")
        if "pins" in r and "edge" not in r:
            raise ValueError("Cell-level pins require an edge")
        if "edge" in r:
            wire=labels[ids[0]]
            ports=[wire[key].split(".")[0] for key in ("a","b")]
            # A later reroute can land on another valid cell of the same matrix.
            # Bind meaningful subparts, never constrain the side of attachment.
            if "pins" not in r and any("--" in v for v in ports):
                r["pins"]=[p if "--" in p and p.split("--")[0]==owner else "" for p,owner in zip(ports,r["edge"])]
            if r.get("pins") is False:r.pop("pins")
            if "pins" in r:
                pins=r["pins"]
                if not isinstance(pins,list) or len(pins)!=2 or not all(isinstance(v,str) and
                        (not v or (v.startswith(owner+"--") and v.count("--")==1 and v.split("--")[1] and "." not in v))
                        for v,owner in zip(pins,r["edge"])):
                    raise ValueError("Use a pair of endpoint--part IDs or empty strings")
        needle=r.pop("evidence")
        if not isinstance(needle,str) or not norm(needle):raise ValueError("Use a nonempty evidence fragment")
        start=norm(needle)
        scoped=[entry for entry in normalized if not r.get("location") or entry[0]==r["location"]]
        matches=[(loc,s) for loc,s,_,_ in scoped if needle in s]
        if not matches:
            matches=[(loc,s) for loc,s,val,joined in scoped if start in val or start in joined]
        if not matches and not r.get("location") and Path(path).suffix.lower() in (".txt",".tex",".md"):
            # Extracted manuscripts wrap sentences. Stop at page boundaries and report real line numbers.
            for j,(loc,s,val,_) in enumerate(normalized):
                if not val or start[:min(len(start),4)] not in val and not any(
                    val.rstrip("-").endswith(start[:n]) for n in (1,2,3)):continue
                span=[s]
                for k in range(j+1,min(len(entries),j+10)):
                    if re.match(r"^\[p\.\d+\]",entries[k][1]):break
                    span.append(entries[k][1])
                    chunk="\n".join(span)
                    if start not in norm(chunk):chunk=join_wrapped(chunk)
                    begin=norm(chunk).find(start)
                    if begin>=0 and begin<len(val):
                        matches.append((loc+" – "+entries[k][0],chunk));break
                if matches:break
        if matches:
            r["location"],text=matches[0]
            r["excerpt"]=clip(text,needle)
        else:r["location"]="原文未定位";r["excerpt"]=""
        if not (r.get("require") or r.get("edge") or r.get("equation") or r.get("inputs")):raise ValueError("Supply a required phrase, equation, input set or directed edge")
        output["checks"].append(r)
    return output


def add_layout(doc,profile):
    # Paired field values make the alternate layout reversible, retaining current style overrides.
    default={n["id"]:n for n in doc["nodes"]}
    if profile["width"]<=0 or profile["height"]<=0:raise ValueError("Bad print size")
    keys={"x","y","w","h","align_to","points","route","via","a","b","a_offset","b_offset","wrapBefore","hidden","gap"}
    edits={}
    for k,fields in profile["overrides"].items():
        if k not in default or not set(fields)<=keys:raise ValueError("Invalid alternate placement for "+k)
        for t,val in fields.items():
            old=default[k].get(t)
            if t in ("a","b") and old.split(".")[0]!=val.split(".")[0]:
                raise ValueError("Changing publication width cannot rewire the method")
            if old!=val:edits.setdefault(k,{})[t]=[old,val]
    doc["publication"]={"at":0,"widths":[doc["width"],profile["width"]],
                         "heights":[doc["height"],profile["height"]],"fields":edits}
def alternate(doc,index=1):
    """Construct a native-size proof for checking the other profile before delivery."""
    from copy import deepcopy
    view=deepcopy(doc)
    layout=view["publication"]
    if layout["at"]==index:return view
    nodes={v["id"]:v for v in view["nodes"]}
    if abs(view["width"]-layout["widths"][layout["at"]])>.01:
        raise ValueError("Check a rescaled, saved profile inside the editor.")
    for key,fields in layout["fields"].items():
        for attr,pair in fields.items():
            val=pair[index]
            if val is None:nodes[key].pop(attr,None)
            else:nodes[key][attr]=deepcopy(val)
    view.update(width=layout["widths"][index],height=layout["heights"][index])
    layout["at"]=index
    return view


def validate_overview(doc,strict=True):
    """Optional author annotations. Keep a hand-edited project loadable after a deletion."""
    review=doc["overview"]
    if not isinstance(review,dict) or not isinstance(review.get("caption",""),str):
        raise ValueError("Use an overview object with optional plain-text caption")
    labels={n["id"]:n for n in doc["nodes"]}
    def ids(items):
        if not isinstance(items,list) or any(not isinstance(k,str) or not k for k in items):
            raise ValueError("Supply a list of object IDs")
        for k in items:
            if strict and k not in labels:raise ValueError("Unknown review object "+k)
        return items
    for k in ("headings","outputs","keep"):
        for name in ids(review.get(k,[])):
            if k=="headings" and strict and labels[name]["kind"]!="label":
                raise ValueError("Use a visible heading label, not its container: "+name)
    if review.get("axis","off") not in ("x","y","off") or review.get("singleAxis","off") not in ("x","y","off"):
        raise ValueError("Review order needs x, y or off")
    families=review.get("families",[])
    if not isinstance(families,list):raise ValueError("Supply a list of comparison families")
    seen,names=set(),set()
    for group in families:
        if not isinstance(group,dict) or not isinstance(group.get("name"),str) or not group['name'].strip():
            raise ValueError("Give each comparison family a name")
        if group["name"] in names:raise ValueError("Use distinct comparison family names")
        names.add(group["name"])
        members=ids(group.get("ids",[]))
        if not members:raise ValueError("Provide one anchor per branch")
        for k in members:
            if k in seen:raise ValueError("List each comparison anchor once: "+k)
            seen.add(k)
