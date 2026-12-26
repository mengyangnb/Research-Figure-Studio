#!/usr/bin/env python3
"""Rank scientific and visual neighbours separately. The manuscript never leaves the computer."""
import argparse, collections, hashlib, html, json, math, re, sys, unicodedata
from pathlib import Path
import fitz
from figure_scout import candidates, inspect, title, contact

ROOT=Path(__file__).resolve().parents[1]
DESIGNS=json.loads((ROOT/"studio/designs.json").read_text(encoding="utf-8"))
SKIP=set("a an the to by in on and our are we that from for of with is or i as it there including its each at into via which then can use using on based this used all where fig figure table arxiv using section method proposed work paper task other has such methods et al".split())
NORM=re.compile(r"[a-z0-9]+|[\u4e00-\u9fff]+")
def clean(text):
    text=unicodedata.normalize("NFKC",text).casefold()
    text=re.sub(r"(?<=[a-z])[-‐]\s*\n\s*(?=[a-z])","",text)
    return " ".join(NORM.findall(text))

def terms(text):
    for w in clean(text).split():
        if w in SKIP or w.isdigit() or len(w)<2:continue
        if '\u4e00'<=w[0]<='\u9fff':
            for j in range(len(w)-1):yield w[j:j+2]
        else:
            yield w[:-1] if len(w)>4 and w.endswith("s") and not w.endswith(("ss","is")) else w

def read_text(path):
    if not path:return ""
    if path.suffix.lower()==".pdf":
        with fitz.open(path) as book:return "\n".join(p.get_text() for p in book)
    return path.read_text(encoding="utf-8-sig")

def heading(page):
    lines=[(max((s['size'] for s in l['spans']),default=0), "".join(s['text'] for s in l['spans']).strip())
           for b in page.get_text('dict',flags=0)['blocks'] for l in b.get('lines',[])
           if l['bbox'][1]<page.rect.height*.46 and l['dir'][0]>.9]
    lines=[(z,v) for z,v in lines if len(v)>3 and 'arxiv:' not in v.lower() and 'open access' not in v.lower()]
    large=max((z for z,_ in lines),default=0)
    return " ".join(v for z,v in lines if z>=large*.94)[:220] or title(page)

def split_body(text):
    hit=list(re.finditer(r"(?im)^\s*(?:\[p\.\d+\]\s*)?(?:\d+\.?\s*)?(?:references|bibliography|参考文献)\s*$",text))
    if not hit:return text,""
    return text[:hit[0].start()],text[hit[0].end():]

def collect(path):
    with fitz.open(path) as doc:
        if not doc.is_pdf:raise ValueError("expected PDF")
        name=re.sub("<[^>]+>","",doc.metadata.get("title") or "").strip()
        if len(name)<12 or name.lower().endswith((".doc",".tex",".docx")):name=heading(doc[0])
        body,refs=split_body("\n".join(p.get_text() for p in doc))
        figures=list(candidates(doc))
        for c in figures:
            c["method"]=method_score(c,body)
        return {"title":name,"lead":clean(body[:3800]),"refs":clean(refs),
                "figures":sorted(figures,key=lambda c:-c["method"])}

def method_score(c,body):
    """Use method-section mentions as evidence, especially for figures after the teaser."""
    cap=c["caption"].lower()
    idx=re.escape(c["figure"])
    score=c["score"]
    if re.search(r"fields, modalities|comparison (?:among|of|with)|existing (?:approaches|methods)|examples of|results on|teaser|performance|对比图|现有工作",cap[:180]):score-=8
    if re.search(r"\b(?:overall (?:pipeline|architecture|scheme)|pipeline of (?:our|the proposed)|overview of (?:our|the proposed)|proposed framework)|整体架构",cap[:150]):score+=4
    if re.search(r"(?:of (?:the )?(?:[a-z-]+ ){0,2}(?:block|layer|submodule|module|construction)| ablation|quantitative)",cap[:90]):score-=3
    pattern=r"(?:fig(?:ure)?\.?\s*|图\s*)"+idx+r"(?!\d)"
    for m in re.finditer(pattern,body,re.I):
        ctx=body[max(0,m.start()-110):m.end()+95]
        if re.search(r"overall|framework|pipeline|overview|architecture|总览|总体|架构",ctx,re.I) and not re.search(r"compar|baseline|existing|现有",ctx,re.I):
            score+=2;break
    return score

def number_in_group(raw,key):
    values={int(s) for s in re.findall(r'\d+',raw)}
    if int(key) in values:return True
    return any(int(a)<=int(key)<=int(b) for a,b in re.findall(r"(\d+)\s*[-–—]\s*(\d+)",raw))

def cited(record,body,refs):
    name=clean(record["title"])
    if not name or len(name)<14:return (0,[])
    ref=clean(refs)
    direct=name in ref or name.replace(" ","") in ref.replace(" ","")
    if not direct:return (0,[])
    # A title in the bibliography is evidence of a citation, not necessarily of a baseline.
    reasons=["参考文献题名匹配"]
    for key,block in re.findall(r"(?ms)^\s*\[(\d+)\]\s*(.*?)(?=^\s*\[\d+\]|\Z)",refs):
        if name.replace(" ","") not in clean(block).replace(" ",""):continue
        hits=[m for m in re.finditer(r"\[[\d,;\s–—\-]{1,48}\]",body) if number_in_group(m.group(),key)]
        if hits:reasons.append(f"[{key}] 正文 {len(hits)} 处")
        if any(re.search(r"\d{1,3}\.\d{1,3}\s+[\d.]+|baselines?|compared (?:to|with)|comparison|基线|对比方法",body[max(0,m.start()-75):m.end()+85],re.I) for m in hits):
            reasons.append("对比段落或数值表候选")
        break
    return (3+len(reasons),reasons)

def overlap(a,b):
    return len(a&b)/max(1,len(a|b))

def rank(text,corpus,focus="",objects="",like="",n=4):
    body,refs=split_body(text)
    # Use only the user's local input. Visual queries exclude the reference list.
    topic=collections.Counter(terms(body[:5200]))
    focus_words=set(terms(focus))
    keywords=set(terms(objects)) or focus_words
    docs=[set(terms(r["lead"])) for r in corpus]
    counts=collections.Counter(w for d in docs for w in d)
    idf=lambda w:1+math.log((len(docs)+1)/(1+counts[w]))
    query=set(w for w,_ in sorted(topic.items(),key=lambda kv:-min(6,kv[1])*idf(kv[0]))[:48])
    def signal(a,b):
        return sum(idf(w) for w in sorted(a&b))/max(1,sum(idf(w) for w in sorted(a)))
    direct=[cited(r,body,refs) for r in corpus]
    seeds=[r for j,r in enumerate(corpus) if direct[j][0]]
    science=[];visual=[]
    favourite=next((z for z in DESIGNS if z["id"]==like),None)
    if like and not favourite:raise ValueError("--like requires a design ID from --list")
    relatives=set(terms(favourite["terms"])) if favourite else set()
    # Without a prompt, prioritize the clearest actions and objects in the paper.
    # Broad task terms would promote almost every method figure.
    automatic=not keywords and not like
    common={"anomaly","anomalie","detection","abnormal","proposed","model","different","training","stage","approach","method","framework","pipeline","input","output","feature","multi","learning","image","inference","normal","network","novel","few","shot","aware","low","high","self","cross","shared","positive","negative","prior"}
    vocabularies=[set(terms(d['terms'])) for d in DESIGNS]
    if automatic:
        counts_body=collections.Counter(terms(body[:65000]))
        pool=(set(counts_body)&set.union(*vocabularies))-common
        priority=lambda k:(-idf(k)*(min(topic.get(k,0),7)*3+min(counts_body[k],16)),k)
        keywords=set(sorted((k for k in pool if topic.get(k) or counts_body[k]>=4),key=priority)[:10])
        if not keywords:keywords=set(sorted(query-common,key=priority)[:8])
    # Expand Chinese mechanism terms for local English captions without a translation API.
    chinese={w for w in keywords|focus_words if '\u4e00'<=w[0]<='\u9fff'}
    if chinese:
        support=sorted(vocabularies,key=lambda group:-len(group&chinese))
        for group in support[:2]:
            if group&chinese:relatives.update(k for k in group-common if k.isascii())
    for j,r in enumerate(corpus):
        score,why=direct[j]
        title_words=set(terms(r["title"]))
        score+=9*signal(query,docs[j])+6*signal(focus_words,docs[j])+2*signal(query,title_words)
        close=[s for s in seeds if s!=r and len(clean(r["title"]))>=14 and clean(r["title"]) in s['refs']]
        if close:
            score+=min(3,len(close)*1.3)
            why.append("已引前作也引用 · "+", ".join(s['id'] for s in close[:3]))
        followers=[s for s in seeds if s!=r and len(clean(s["title"]))>=14 and clean(s["title"]) in r.get('refs','')]
        if followers:
            score+=min(2,len(followers)*.85)
            why.append("与本文同引 · "+", ".join(s['id'] for s in followers[:3]))
        words=sorted(focus_words&docs[j]) or sorted(query&title_words)
        if words:why.append("术语 · "+" / ".join(words[:7]))
        row={k:r[k] for k in ("id","pdf","title","sha256")}
        if r["figures"]:
            top=r["figures"][0]
            science.append(dict(row,score=round(score,3),reasons=why,figure=top))
            for c in r["figures"]:
                ink=set(terms(c["caption"]))
                v=13*signal(keywords,ink)+4*signal(relatives,ink)+2*signal(focus_words,ink)+min(18,c['method'])*.18
                if c['method']<2 or not ink&(keywords|relatives|focus_words):continue
                visual.append(dict(row,score=round(v,3),figure=c,reasons=["图注交集 · "+" / ".join(sorted(ink&(keywords|relatives|focus_words))[:9])]))
    designs=[]
    for r in DESIGNS:
        vocab=set(terms(r['terms']+" "+r["name"]))
        relevance=5*signal(vocab,focus_words)+2*signal(vocab,keywords)+signal(vocab,query)+3*overlap(vocab,relatives)
        if relevance>0:designs.append(dict(r,score=round(relevance,4)))
    def best(rows):
        return sorted((r for r in rows if r["score"]>0),key=lambda r:(-r["score"],r["id"]))
    order=best(visual);unique={}
    for r in order:unique.setdefault(r["id"],r)
    return {"auto_terms":sorted(keywords) if automatic else [],"science":best(science)[:n],"visual":list(unique.values())[:n],"designs":best(designs)[:max(3,n)]}
def save_report(result,out):
    esc=html.escape
    body=['''<!doctype html><html lang="zh-Hans"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>构图参考 · Research Figure Studio</title><style>
body{max-width:1240px;margin:auto;padding:4vw;background:#f6f7f8;color:#192f34;font:15px/1.6 system-ui}
h1{font-size:32px;margin:0}h2{font-size:20px;margin:32px 0 12px}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:18px}
article{padding:18px;border:1px solid #dbe3e6;border-radius:12px;background:white;overflow-wrap:anywhere}
img{width:100%;height:240px;object-fit:contain}b,small{display:block;color:#156c65}
p,small{margin:6px 0}summary{cursor:pointer}code{color:#355472}
</style><h1>构图参考</h1>本地候选 · 先打开图，核对完整方法和图注。相似度不代表方法等价。''']
    for kind,heading in [('science','方法与引用'),('visual','图形与关系'),('designs','可编辑画法')]:
        body.append('<h2>'+heading+'</h2><main>')
        for r in result[kind]:
            if kind=='designs':
                body.append('<article><small>'+esc(r['layout'])+'</small><strong>'+esc(r['name'])+'</strong><p>'+esc(r['action'])+'</p><small>核对 · '+esc(r['check'])+'</small><code>'+esc(" · ".join(r["kits"]))+'</code></article>')
                continue
            f=r['figure'];pic=r.get("image","")
            preview=f'<a href="{esc(pic)}"><img alt="候选页" src="{esc(pic)}"></a>' if pic else '<p>请查看 PDF 原页</p>'
            body.append('<article>'+preview+'<b>'+esc(f'{r["id"]}　p.{f["page"]} · Fig. {f["figure"]}')+'</b>'+
                        esc(r["title"])+'<small>'+esc(" · ".join(r["reasons"]))+'</small><details><summary>图注和来源</summary>'+
                        esc(f["caption"])+'<p>'+esc(Path(r['pdf']).name)+'</p></details></article>')
        if not result[kind]:body.append("<p>本次未找到可靠候选，调整机制词或补充已获准的参考文献。</p>")
        body.append("</main>")
    if result.get("atlas"):
        body.append('<h2><a href="atlas.html">同一动作的构图对照</a></h2><p>本地参考图与画法归类，仅用于设计。点击对照不同领域、构图和强调色。</p>')
    body.extend('<p>'+esc(x)+'</p>' for x in result["notes"])
    (out/'index.html').write_text(''.join(body)+'</html>',encoding='utf-8')
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

def run(a):
    if a.list:
        for r in DESIGNS:print(r["id"],r["name"],"·"," ".join(r["kits"]))
        return
    if not a.out or not (a.paper or a.focus or a.objects or a.like):raise ValueError("Use --out and a paper, --focus, --like or --objects")
    if not 1<=a.top<=12:raise ValueError("--top must be 1..12")
    paper=read_text(a.paper)
    fingerprint=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    seen={fingerprint(f) for f in ([a.paper] if a.paper else [])}
    start=clean(paper[:1000]);notes=[];corpus=[]
    files=[]
    for lib in a.library:
        if lib.is_file() and lib.suffix.lower()==".pdf":files.append(lib)
        elif lib.is_dir():files.extend(sorted(p for p in lib.iterdir() if p.suffix.lower()==".pdf" and not p.is_symlink()))
        else:raise ValueError("Supply a reference folder or PDF: "+str(lib))
    cache={}
    if a.cache and a.cache.exists():
        saved=json.loads(a.cache.read_text(encoding='utf-8'))
        if saved.get("format")!="rfs-catalog-1":raise ValueError("Not a local reference index")
        cache=saved["papers"]
    for path in files:
        if any(s.casefold() in path.name.casefold() for s in a.exclude):continue
        try:
            digest=fingerprint(path)
            if digest in seen:continue
            seen.add(digest)
            if digest not in cache:cache[digest]=collect(path)
            rec=cache[digest]
            name=clean(rec["title"])
            if len(name)>18 and name.replace(" ","") in start.replace(" ",""):
                notes.append("已跳过疑似同题版本 · "+path.name);continue
            if not rec['figures']:notes.append("未定位图注 · "+path.name+"，需人工查页")
            corpus.append(dict(rec,id=f"r{len(corpus)+1:03}",pdf=str(path.resolve()),sha256=digest))
        except Exception as exc:notes.append("请复查 "+path.name+" · "+str(exc))
    if a.cache:
        a.cache.parent.mkdir(exist_ok=True,parents=True)
        a.cache.write_text(json.dumps(dict(format="rfs-catalog-1",papers=cache),ensure_ascii=False),encoding="utf-8")
    result=rank(paper,corpus,a.focus,a.objects,a.like,a.top)
    if result.get("auto_terms"):notes.append("从正文提取图形检索词 · "+" / ".join(result["auto_terms"]))
    result["notes"]=notes
    result["count"]=len(corpus)
    a.out.mkdir(parents=True,exist_ok=False)
    if getattr(a,'atlas',None):
        from atlas import read,nearest,gallery
        rows=read(a.atlas)
        picks=nearest(rows,paper,a.objects or a.focus,getattr(a,"domain",""),n=max(3,a.top))
        result["atlas"]=picks
        if picks:
            gallery(a.out/"atlas.html",a.atlas,picks)
            for r in picks:print("atlas",r["id"],"/".join(r["matched"]+r["actions"]))
        else:notes.append("本地画法库没有可靠命中。")
    used={}
    for kind in ("science","visual"):
        for r in result[kind]:
            f=r['figure'];k=(r['id'],f['page'],f['figure'])
            if k not in used:
                try:used[k]=inspect(dict(id=r['id'],pdf=r['pdf'],page=f['page'],figure=f['figure']),Path('.'),a.out,1)
                except Exception as exc:notes.append("预览失败 · "+r["id"]+" · "+str(exc));continue
            r["image"]=used[k]['previews'][0]['preview']
            print(kind,Path(r['pdf']).name,f"p.{f['page']} Fig.{f['figure']}",' / '.join(r['reasons']))
    if used:contact(a.out,list(used.values()))
    for d in result["designs"]:print("design",d["id"],d["name"],d["action"],"复查",d["check"],d["kits"])
    for note in notes:print("Review",note,file=sys.stderr)
    save_report(result,a.out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("paper",nargs="?",type=Path,help="Approved PDF or extracted manuscript.txt")
    p.add_argument("--library",type=Path,action="append",default=[],help="Explicit local reference folder (non-recursive) or PDF")
    p.add_argument("--exclude",action="append",default=[],help="Skip filenames containing this literal before reading")
    p.add_argument("--atlas",type=Path,help="Authorised local reference-only index.json")
    p.add_argument("--domain",default="",help="Domain hint for atlas retrieval")
    p.add_argument("--focus",default="",help="Method and mechanism keywords")
    p.add_argument("--objects",default="",help="Desired diagram entities")
    p.add_argument("--like",default="",help="Preferred relation ID")
    p.add_argument("--list",action="store_true")
    p.add_argument("--cache",type=Path,help="Optional private reusable PDF index")
    p.add_argument("--top",type=int,default=3)
    p.add_argument("--out",type=Path,help="New private output folder")
    try:run(p.parse_args())
    except Exception as e:sys.exit(str(e))
