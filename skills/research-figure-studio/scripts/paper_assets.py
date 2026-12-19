#!/usr/bin/env python3
"""Index visible image placements on selected PDF pages. Inspect first, export by ID.
Only give this script a permitted copy. Never use it to discover an excluded figure.
"""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import fitz


def pages(value, total):
    out=set()
    for part in value.split(","):
        if not re.fullmatch(r"\d+(?:-\d+)?",part):raise ValueError("Use page numbers such as 6,8-10")
        a,b=map(int,(part.split("-")*2)[:2])
        if not 1<=a<=b<=total:raise ValueError("Page range outside document")
        out.update(range(a,b+1))
    return sorted(out)


def catalog(pdf, selected):
    entries=[]
    for page_no in selected:
        p=pdf[page_no-1]
        rows=[]
        for im in p.get_image_info(hashes=True,xrefs=True):
            b=fitz.Rect(im['bbox'])*p.rotation_matrix
            visible=b & p.rect
            if visible.is_empty or min(visible.width,visible.height)<.25:continue
            a,c,d,e,_,_=im['transform']
            ppi=min(72*im["width"]/max(.001,math.hypot(a,c)),72*im["height"]/max(.001,math.hypot(d,e)))
            rows.append(dict(page=page_no,box=[round(x,3) for x in visible],pixels=[im["width"],im["height"]],
                             object=im.get("xref",0),ppi=round(ppi,1),fingerprint=im['digest'].hex(),
                             partial=not p.rect.contains(b),transformed=bool(p.rotation or a<=0 or e<=0 or abs(c)+abs(d)>.001)))
        rows.sort(key=lambda r:(round(r['box'][1]/3),r['box'][0]))
        for i,r in enumerate(rows,1):
            r["id"]=f"p{page_no:02}i{i:03}"
            entries.append(r)
    return entries


def native(pdf,entry):
    key=entry['object']
    if not key or entry['partial'] or entry['transformed']:
        raise ValueError("Only upright, unclipped, directly embedded objects are candidates for native extraction. Use --as-seen for this placement.")
    info=pdf.extract_image(key)
    if not info:raise ValueError('No standalone image for '+entry['id'])
    if not info.get('smask') and info["ext"] in ('png','jpeg'):
        return info['image'],info['ext']
    pix=fitz.Pixmap(pdf,key)
    if pix.colorspace and pix.colorspace.n>3:pix=fitz.Pixmap(fitz.csRGB,pix)
    if info.get('smask'):
        if pix.alpha:pix=fitz.Pixmap(pix,0)
        pix=fitz.Pixmap(pix,fitz.Pixmap(pdf,info['smask']))
    return pix.tobytes("png"),"png"


def visible(pdf,entry,side=None):
    page=pdf[entry["page"]-1]
    rect=fitz.Rect(entry["box"])
    zoom=entry['ppi']/72 if side is None else side/max(.1,rect.width,rect.height)
    zoom=min(zoom,4096/max(rect.width,rect.height))
    return page.get_pixmap(matrix=fitz.Matrix(zoom,zoom),clip=rect,alpha=False,annots=False).tobytes('png')


def proof(pdf,items,path):
    with fitz.open() as output:
        for i,row in enumerate(items):
            if not i%30:
                q=output.new_page(width=600,height=684)
                q.insert_text((16,22),'PDF ASSETS    /    Visible placements    /    '+str(1+i//30),
                              fontsize=11,fontname='hebo',color=(.1,.23,.3))
            left=16+114*(i%5);top=35+106*((i//5)%6)
            view=fitz.Rect(left,top,left+104,top+70)
            q.draw_rect(view,fill=(.96,.97,.98),color=None)
            q.insert_image(view,stream=visible(pdf,row,180),keep_proportion=True)
            q.insert_text((left,top+81),row['id'],fontsize=8.75,fontname='hebo')
            q.insert_text((left,top+92),' x '.join(map(str,row['pixels']))+' px   /   '+str(row["object"] or "inline"),
                           fontsize=8,color=(.24,.33,.4))
        if len(output):output.save(str(path),deflate=True,garbage=4)


def run(source,selected,out,take=(),as_seen=False):
    source,out=Path(source),Path(out)
    if out.exists():raise FileExistsError("Choose a fresh output folder")
    with fitz.open(source) as doc:
        if not doc.is_pdf:raise ValueError("Use a PDF")
        pg=pages(selected,len(doc))
        items=catalog(doc,pg)
        picks=set(take)
        if picks-set(r['id'] for r in items):raise ValueError("Selection absent from these pages")
        docref=dict(source=source.name,sha256=sha256(source.read_bytes()).hexdigest(),pages=pg,
                    scope="Placements are candidates, not independent samples. Confirm labels, overlays, rights and masks against the page.",
                    placements=items)
        recordings=[]
        for row in items:
            if row['id'] not in picks:continue
            data,ext=(visible(doc,row),'png') if as_seen else native(doc,row)
            filename=row["id"]+'.'+ext
            row.update(file=filename,mode='visible' if as_seen else 'native',sha256=sha256(data).hexdigest())
            recordings.append((filename,data))
        out.mkdir(parents=True,exist_ok=False)
        proof(doc,items,out/'atlas.pdf')
        for filename,data in recordings:(out/filename).write_bytes(data)
        (out/'assets.json').write_text(json.dumps(docref,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        return docref


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf')
    parser.add_argument('--pages',required=True,help='Visible and permitted pages, 1-based')
    parser.add_argument('--out',required=True)
    parser.add_argument('--take',nargs='+',default=[],help='Pick specific placement IDs after inspecting the atlas and manuscript')
    parser.add_argument('--as-seen',action='store_true',help='Render PDF placement with overlays instead of extracting a native image')
    args=parser.parse_args()
    try:
        d=run(args.pdf,args.pages,args.out,args.take,args.as_seen)
        print(len(d["placements"]),'placements;',len(args.take),'selected. Verify the sample and channel against the original page.')
    except (OSError,ValueError,RuntimeError) as e:parser.error(str(e))
