"""Build local implementation anchors. No source file is embedded by default."""
import argparse, hashlib, json, re, subprocess, sys
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

EXT=set(".py .cpp .c .h .cu .cc .hpp .m .jl .r .rs .go .js .ts .yaml .yml .toml .json .ini .cfg .sh .java .scala .lua .tex .md .txt".split())
digest=lambda x:hashlib.sha256(x).hexdigest()

def read_source(root,relative):
    # Only author-supplied code roots may resolve relative paths.
    if not isinstance(relative,str) or "\\" in relative or ":" in relative:raise ValueError("Use a project-relative POSIX path")
    rel=PurePosixPath(relative)
    if rel.is_absolute() or any(x.startswith(".") for x in rel.parts) or rel.suffix.lower() not in EXT:
        raise ValueError("Use a relative source or configuration path")
    root=root.resolve(strict=True)
    path=(root/rel).resolve()
    if not path.is_relative_to(root) or any(x.startswith(".") for x in path.relative_to(root).parts):
        raise ValueError("Reference leaves the selected source folder")
    if not path.is_file():raise FileNotFoundError("Source not found")
    if path.stat().st_size>8_000_000:raise ValueError("Choose text files up to 8 MB")
    data=path.read_bytes()
    text=data.decode("utf-8-sig").replace("\r\n","\n").replace("\r","\n")
    if "\x00" in text:raise ValueError("Expected a UTF-8 text source")
    return digest(data),text.split("\n")

def anchor(lines,rule):
    loc=rule.get("lines")
    key=rule.get("find")
    if loc is not None:
        if not (isinstance(loc,list) and len(loc)==2 and all(type(x) is int for x in loc)
                and 1<=loc[0]<=loc[1]<=len(lines) and loc[1]-loc[0]<80):
            raise ValueError("Use a 1-based [first,last] range up to 80 lines")
        if key and key not in "\n".join(lines[loc[0]-1:loc[1]]):raise ValueError("Text not found inside range")
    elif isinstance(key,str) and key.strip() and "\n" not in key:
        hits=[i+1 for i,s in enumerate(lines) if key in s]
        if len(hits)!=1:raise ValueError("Source text needs exactly one match or explicit lines")
        loc=hits*2
    else:raise ValueError("Give lines or a unique find string")
    return loc

def rev(root):
    if not (root/'.git').exists():return ""
    try:
        head=subprocess.check_output(['git','-C',str(root),'rev-parse','--verify','HEAD'],stderr=subprocess.DEVNULL,timeout=3).decode().strip()
        if re.fullmatch(r"[0-9a-f]{40,64}",head):return head
    except (OSError,subprocess.SubprocessError):pass
    return ""

def bind(doc,root,snippets=False):
    checks=doc["manuscript"]["checks"]
    sources={};version=rev(root) if root else ""
    for r in checks:
        rules=r.pop("code",[])
        r.pop("sources",None)
        if not rules:continue
        if not isinstance(rules,list) or not root:raise ValueError("A code list needs an explicit --code-root")
        output=[]
        for item in rules:
            f=item["file"]
            if f not in sources:sources[f]=read_source(root,f)
            file_hash,lines=sources[f]
            a,b=anchor(lines,item)
            excerpt="\n".join(lines[a-1:b])
            if not excerpt.strip():raise ValueError("Cannot cite blank lines")
            status=item.get("status","review")
            if status not in ("review","aligned","simplified","conflict"):raise ValueError("Unknown code review status")
            s=dict(file=f,lines=[a,b],sha256=file_hash,block=digest(excerpt.encode()),status=status,note=str(item.get("note",""))[:600])
            if version:s["revision"]=version
            if snippets:s["excerpt"]=excerpt[:600]+("…" if len(excerpt)>600 else "")
            if item.get("url"):
                parts=urlsplit(item["url"])
                if parts.scheme!="https" or not parts.netloc or parts.username or parts.password:
                    raise ValueError("Use an HTTPS permalink without credentials")
                s["url"]=item["url"]
            output.append(s)
        r["sources"]=output
    return checks

def source_status(entry,root,cache=None):
    cache=cache if cache is not None else {}
    f=entry["file"]
    if f not in cache:
        try:cache[f]=read_source(root,f)
        except (OSError,ValueError):return "unavailable",None
    digest_file,rows=cache[f]
    a,b=entry["lines"]
    if not (type(a) is int and type(b) is int and 1<=a<=b<=a+79):return "unavailable",None
    def same(i):
        return digest("\n".join(rows[i:i+b-a+1]).encode())==entry['block']
    if same(a-1):
        return ("unchanged" if digest_file==entry["sha256"] else "other-lines"),[a,b]
    if len(rows)*(b-a+1)>4_000_000:return "review",None
    matches=[]
    for i in range(len(rows)-(b-a)):
        if same(i):matches.append([i+1,i+b-a+1])
        if len(matches)>1:return "ambiguous",None
    return ("moved",matches[0]) if matches else ("changed",None)

def verify(doc,root):
    out=[];cache={}
    for r in doc.get("manuscript",{}).get("checks",[]):
        for entry in r.get("sources",[]):
            status,found=source_status(entry,root,cache)
            out.append(dict(name=r["name"],ids=r["ids"],file=entry["file"],before=entry["lines"],now=found,
                            status=status,assessment=entry["status"]))
    return out

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("editor",type=Path)
    p.add_argument("--code-root",type=Path,required=True)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    from handoff import read_payload
    items=verify(read_payload(a.editor)["doc"],a.code_root)
    if not items:sys.exit("No code references in this project")
    data=json.dumps(items,indent=2,ensure_ascii=False)
    if a.out:
        with a.out.open("x",encoding="utf-8") as f:f.write(data+"\n")
    print(data)
    sys.exit(int(any(row["status"] not in ("unchanged","other-lines") or row["assessment"]=="conflict" for row in items)))
