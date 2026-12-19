#!/usr/bin/env python3
"""Extract only reviewed geometries from the supplied model template.

One-way read of numeric DrawingML positions, solid colours and cell IDs.
No rendering, linked resources, embedded files, slide images, text or macros.
This is intentionally not a general PPTX renderer. Other decks can be
inventoried without the source-specific preset. Python 3.9+ standard library.
"""
from pathlib import Path
import argparse,hashlib,json,math,re,sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

EXPECTED="ca9e498160d5c24b172edc643cbb74ac063f05572ee3e90e3c957801d109e08d"
# Key, page, PowerPoint group ID, default drawing width (pt).
GROUPS=[
 ("funnel",52,33,70),("growth",52,229,58),("sheets",52,1223,42),
 ("bands",52,29,25),("channels",6,34,46),("join",51,277,34),
 ("kernel",52,44,30),("field",52,3,41),("remap",52,95,75),
 ("tiles",52,226,63),("nine",52,198,48),("four",52,159,34),
 ("network",52,274,53),("strip",51,7,48),("cross",51,10,14),
 ("plus",51,21,14),("inner",51,217,14),
]

def read(z,k):
    info=z.getinfo(k)
    if info.file_size>24000000:raise ValueError("Oversize XML part: "+k)
    b=z.read(info)
    if b'\0' in b or re.search(rb'<!\s*(DOCTYPE|ENTITY)',b,re.I):
        raise ValueError("Unsupported XML declaration")
    return ET.fromstring(b)

def slide(z,i):
    return read(z,"ppt/slides/slide%d.xml"%i).find(".//{*}spTree")

def tag(g):
    return g.tag.split('}')[-1]

def shape_id(g):
    return int(g.find('./*/{*}cNvPr').get('id'))

def transform(g):
    return g.find('./*/{*}xfrm')

def coords(g,inner=False):
    elem=transform(g)
    a,b=('chOff','chExt') if inner else ('off','ext')
    return tuple(int(elem.find('{*}'+v).get(k))for v,k in [(a,'x'),(a,'y'),(b,'cx'),(b,'cy')])

def variants():
    return ['rect','cube','ellipse','parallelogram','line','straightConnector1']

def inventory(z):
    ids=sorted(int(m[1])for s in z.namelist()if (m:=re.fullmatch(r'ppt/slides/slide(\d+)\.xml',s)))
    if len(ids)>2000:raise ValueError("Too many slides")
    for i in ids:
        t=slide(z,i)
        for g in t.findall('./{*}grpSp'):
            kinds=[q.get('prst')for q in g.findall('.//{*}prstGeom')]
            yield dict(part=i,group=shape_id(g),kinds=sorted(set(kinds)),shapes=len(kinds),
                text=any((v.text or '').strip()for v in g.findall('.//{*}t')),
                media=len(g.findall('.//{*}pic')),frames=len(g.findall('.//{*}graphicFrame')))

def rows(g,frame,background=None):
    """Map nested group-local coordinates into the visible slide plane."""
    x,y,w,h=frame
    a,b,c,d=coords(g,True)
    if c<=0 or d<=0 or any(transform(g).get(k)for k in ('rot','flipH','flipV')):
        raise ValueError("Unsupported group transform")
    bg=g.find('./{*}grpSpPr/{*}solidFill/*')
    if bg is not None:background=bg.get('val')
    for s in g:
        if tag(s) in ('nvGrpSpPr','grpSpPr','extLst'):continue
        if tag(s) not in ('grpSp','sp','cxnSp'):raise ValueError("Unexpected media")
        l,t,u,v=coords(s)
        box=x+(l-a)/c*w,y+(t-b)/d*h,u/c*w,v/d*h
        if tag(s)=='grpSp':
            yield from rows(s,box,background)
            continue
        pre=s.find('./{*}spPr/{*}prstGeom')
        kind=pre.get('prst')
        if kind not in variants():raise ValueError(kind)
        e=transform(s)
        ang=int(e.get("rot","0"))/60000
        fill=s.find('./{*}spPr/{*}solidFill/*')
        solid=fill.get('val') if fill is not None else background if s.find('./{*}spPr/{*}grpFill')is not None else None
        lum=s.find('./{*}spPr/{*}solidFill/*/{*}lumOff')
        adjust=pre.find('./{*}avLst/{*}gd')
        p=float(adjust.get('fmla').split()[-1])/100000 if adjust is not None else .25
        if kind not in ('line','straightConnector1') and ang%360:raise ValueError("Rotated face")
        fx,fy=[e.get(k) in ('1','true')for k in ('flipH','flipV')]
        if kind not in ('line','straightConnector1','rect','ellipse') and (fx or fy):raise ValueError("Flipped prism")
        yield dict(id=shape_id(s),shape=kind,box=[round(q,4) for q in box],color=solid,
                   level=int(lum.get("val"))if lum is not None else None,
                   adjust=p,flipX=fx,flipY=fy,angle=ang)

def extract(z):
    """Extract structural primitives and the source palette without linked content."""
    result={}
    for key,i,no,width in GROUPS:
        group=next(g for g in slide(z,i).findall('./{*}grpSp') if shape_id(g)==no)
        # The circle of 51/217 contains a tiny white '=' under the dot. Omit this vestige.
        text=''.join((v.text or '').strip()for v in group.findall('.//{*}t'))
        if text and (i,no,text)!=(51,217,'='):raise ValueError("Text-bearing group")
        _,_,w,h=coords(group)
        rows0=list(rows(group,(0,0,width,round(width*h/w,4))))
        result[key]=dict(page=i,group=no,w=width,h=round(width*h/w,4),items=rows0)
    chips=[]
    for g in slide(z,53).findall('./{*}sp'):
        if g.find('./{*}spPr/{*}prstGeom').get('prst')!='roundRect':continue
        a,b,w,h=coords(g)
        col=g.find('./{*}spPr/{*}solidFill/{*}srgbClr').get('val')
        if not re.fullmatch('[0-9A-F]{6}',col):raise ValueError("Non-RGB chip")
        chips.append((a/12700,b/12700,shape_id(g),'#'+col))
    bins=[]
    for x,y,num,c in sorted(chips,key=lambda t:t[1]):
        if not bins or abs(bins[-1][0]-y)>4:bins.append((y,[]))
        bins[-1][1].append((x,num,c))
    assert [len(b)for _,b in bins]==[10,10,10,9,7]
    palettes=[]
    for j,(_y,b) in enumerate(bins):
        b.sort()
        for row in ([b[:5],b[5:]] if j<3 else [b]):
            palettes.append(dict(numbers=[q[1]for q in row],colors=[q[2]for q in row]))
    return dict(sha256=EXPECTED,groups=result,palettes=palettes)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=Path)
    ap.add_argument("--extract",type=Path,help="New output JSON, for this specific 53-page template only")
    ap.add_argument("--slide",type=int,help="List groups from a numbered XML slide part")
    args=ap.parse_args()
    if args.source.stat().st_size>256000000:raise ValueError("File too large")
    with ZipFile(args.source) as z:
        if args.extract:
            if hashlib.sha256(args.source.read_bytes()).hexdigest()!=EXPECTED:
                raise ValueError("Different template. Review group numbers before using this preset.")
            data=extract(z)
            with args.extract.open("x",encoding="utf-8")as f:
                json.dump(data,f,ensure_ascii=False,separators=(',',':'),allow_nan=False)
                f.write("\n")
            print(len(data['groups']),"groups,",sum(len(v['colors'])for v in data['palettes']),"swatches")
        else:
            for row in inventory(z):
                if args.slide is None or args.slide==row["part"]:
                    print(json.dumps(row,ensure_ascii=False))

if __name__=="__main__":main()
