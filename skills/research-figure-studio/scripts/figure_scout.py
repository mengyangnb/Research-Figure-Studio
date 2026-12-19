#!/usr/bin/env python3
"""Index paper PDFs and render candidate method diagrams. Scores order inspection, never certify relevance."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import fitz

CAPTION = re.compile(r'^\s*(?:fig(?:ure)?\.?\s*|图\s*)([A-Z]?\d+(?:\.\d+)?)\s*(?:[.:：。]|(?=[\u4e00-\u9fff]))',re.I)
POS = ((r'pipeline|framework|overview|architecture|框架|架构|流程|总览',6),
       (r'proposed|propose|consists of|architecture|input.+output|network|ours|本文|所提',3),
       (r'branch|encoder|decoder|stage|module|training|inference|feature|分支|特征|模块',2))
NEG = r'qualitative|quantitative|ablation|scatter plot|performance|comparison|example results|curve|visualization|样例|消融|结果对比|可视化结果'


def title(page):
    runs=[s for b in page.get_text('dict',flags=0)['blocks'] for l in b.get("lines",[]) for s in l["spans"]
          if len(s["text"].strip())>5 and s['bbox'][1]<page.rect.height*.52]
    return max(runs,key=lambda s:s["size"])["text"][:160] if runs else ""


def candidates(doc):
    for pn,p in enumerate(doc,1):
        for block in p.get_text("blocks"):
            s=re.sub(r'-\s*\n\s*([a-z])',r'\1',block[4])
            s=' '.join(s.split())
            match=CAPTION.match(s)
            if not match:
                continue
            x,y,r,b=block[:4]
            score=sum(w for regex,w in POS if re.search(regex,s,re.I))
            score+=3*(r-x>p.rect.width*.62)+int(pn<=6)-int(pn>10)
            lead=s[match.end():][:100]
            if re.search(r'pipeline|overview|overall|framework|框架|整体',lead,re.I):
                score+=3
            if re.search(r'(module|block|layer) (architecture|details)|is a unified module|子模块',lead,re.I):
                score-=2
            if re.search(NEG,s,re.I):
                score-=5
            yield dict(page=pn,figure=match.group(1),caption=s[:1150],score=score,
                       caption_box=[round(t,2) for t in block[:4]])


def inspect(row,root,out,count):
    file=(root/row['pdf']).resolve()
    rec={"id":row["id"],"source":row.get("url") or file.name,
         "file":file.name,"sha256":sha256(file.read_bytes()).hexdigest()}
    with fitz.open(str(file)) as doc:
        rec["pages"]=len(doc)
        rec["title_hint"]=row.get("title") or doc.metadata.get("title") or title(doc[0])
        pool=sorted(candidates(doc),key=lambda r:-r["score"])
        rec["candidates"]=pool
        picks=[x for x in pool if ('page' not in row or row["page"]==x["page"]) and
               ('figure' not in row or str(row["figure"])==x["figure"])]
        if "page" in row and not picks and not row.get("figure"):
            picks=[dict(page=row["page"],figure="check",caption="Inspect page visually")]
        if not picks:
            raise ValueError("No matching caption. Inspect original, then set page and optionally box.")
        shots=[]
        for j,rec0 in enumerate(picks[:count]):
            one=dict(rec0)
            pn=one['page']
            if type(pn) is not int or not 1<=pn<=len(doc):
                raise ValueError("Invalid page number")
            page=doc[pn-1]
            full=page.rect
            if row.get('box'):
                if 'page' not in row:
                    raise ValueError("An exact crop requires page")
                clip=fitz.Rect(row['box'])
                if clip.is_empty or not full.contains(clip):
                    raise ValueError("Bad crop in PDF points")
                one['crop']="explicit"
            elif one.get("caption_box") and not page.rotation:
                x,y,r,b=one['caption_box']
                # Keep context above the caption. Use a page fallback for small, low or unusual figures.
                if r-x<full.width*.53 or y>.70*full.height or y<80:
                    clip=full
                    one["crop"]="page"
                else:
                    clip=fitz.Rect(max(0,x-13),max(0,y-.62*full.height),min(full.width,r+13),min(full.height,b+8))
                    one["crop"]="candidate"
            else:
                clip=full
                one["crop"]="page"
            scale=min(3.,1500/clip.width,1700/clip.height)
            pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=clip,alpha=False,annots=False)
            fileout=out/(row["id"]+f"-p{pn}-f{one['figure']}-{j+1}.png")
            pix.save(str(fileout))
            one.update(preview=fileout.name,clip=[round(t,2) for t in clip],preview_sha256=sha256(fileout.read_bytes()).hexdigest())
            shots.append(one)
        rec["previews"]=shots
        return rec


def contact(out,rows):
    # A contact sheet for private reading only. Never insert the sheet into a manuscript.
    picks=[(str(r["id"]),o) for r in rows for o in r.get('previews',[])]
    for start in range(0,len(picks),6):
        with fitz.open() as canvas:
            items=picks[start:start+6]
            page=canvas.new_page(width=1120,height=350*((len(items)+1)//2))
            for j,(key,o) in enumerate(items):
                x=560*(j%2)
                y=350*(j//2)
                label=f"{key}    p. {o['page']}    Fig. {o['figure']}"
                if label.isascii():
                    page.insert_text((x+11,y+17),label,fontsize=12,fontname='hebo')
                else:
                    page.insert_text((x+11,y+17),label,fontsize=12,fontname='china-s')
                page.insert_image(fitz.Rect(x+10,y+23,x+550,y+343),filename=str(out/o['preview']))
            page.get_pixmap(matrix=fitz.Matrix(1.32,1.32)).save(str(out/f"sheet-{1+start//6}.png"))


def main(a):
    if not 1<=a.top<=5:
        raise ValueError("--top must be 1..5")
    if a.input.is_dir():
        root=a.input
        rows=[dict(id=f"ref{i+1:02d}",pdf=f.name) for i,f in enumerate(sorted(root.iterdir())) if f.suffix.lower()=='.pdf']
    else:
        root=a.input.parent
        rows=json.loads(a.input.read_text(encoding="utf-8"))
    if not isinstance(rows,list) or not rows:
        raise ValueError("Supply a directory of PDFs or a nonempty JSON array")
    ids=set()
    for row in rows:
        key=row["id"]
        if not re.fullmatch(r'[\w-]{1,50}',key) or key.casefold() in ids:
            raise ValueError("Use unique, short alphanumeric IDs")
        ids.add(key.casefold())
    a.out.mkdir(parents=True,exist_ok=False)
    results=[]
    for row in rows:
        try:
            rec=inspect(row,root,a.out,a.top)
            pick=rec['previews'][0]
            print(row['id'],row["pdf"],"p.",pick['page'],"Fig.",pick['figure'],pick['caption'][:90])
        except Exception as e:
            rec=dict(id=row['id'],source=row.get('url',row.get('pdf')),error=str(e))
            print("Review",row['id'],e,file=sys.stderr)
        results.append(rec)
    (a.out/"papers.json").write_text(json.dumps(results,indent=2,ensure_ascii=False)+"\n",encoding='utf-8')
    contact(a.out,results)
    return int(any('error' in r for r in results))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path,help="Folder of local PDFs, or JSON array of id/pdf and optional url, page, figure, box")
    p.add_argument('--out',type=Path,required=True,help="New private directory for contact sheets and per-figure previews")
    p.add_argument('--top',type=int,default=1)
    try:
        sys.exit(main(p.parse_args()))
    except Exception as e:
        print(f"{type(e).__name__}: {e}",file=sys.stderr)
        sys.exit(2)
