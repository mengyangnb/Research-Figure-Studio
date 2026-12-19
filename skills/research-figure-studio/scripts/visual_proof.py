#!/usr/bin/env python3
"""Compare studio drafts at equal width with/without text. Load JSON, never execute HTML."""
import argparse
import base64
from pathlib import Path
import json
import sys
import fitz
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'studio'))
import drawing
from handoff import read_payload


def inspect(path,width=540,advice=None):
    obj=read_payload(path)
    doc=obj['doc']
    res=obj['resources']
    drawing.unpack=lambda s:base64.b64decode(s).decode('latin1')
    if doc['width']<=0 or doc['height']<=0 or doc['height']/doc['width']>8:
        raise ValueError("Check figure dimensions")
    scene=drawing.render_model(doc,res['faces'])
    if advice is not None:advice.extend(drawing.flow_advice(doc,scene))
    result={}
    for mute in (False,True):
        if mute:
            for n in doc["nodes"]:
                if n["kind"]=="label":n["hidden"]=True
        pdf=drawing.as_pdf(doc,scene,res['faces'],res['pictures']).encode('latin1')
        with fitz.open(stream=pdf,filetype="pdf") as src:
            page=src[0]
            s=width/page.rect.width
            rgb=page.get_pixmap(matrix=fitz.Matrix(s,s))
            result["silhouette" if mute else "proof"]=rgb
            if not mute:
                result["gray"]=page.get_pixmap(matrix=fitz.Matrix(s,s),colorspace=fitz.csGRAY)
    return result


def reference(spec,width):
    """Load an authorised, non-target figure crop. Optional @left,top,right,bottom in fractions."""
    spec=str(spec)
    filename,sep,tail=spec.rpartition('@')
    area=(0.,0.,1.,1.)
    if sep and not Path(spec).is_file():
        area=tuple(float(v) for v in tail.split(','))
        if len(area)!=4 or not (0<=area[0]<area[2]<=1 and 0<=area[1]<area[3]<=1):
            raise ValueError("Use @left,top,right,bottom within the unit square")
    else:
        filename=spec
    f=Path(filename)
    if not f.is_file() or f.stat().st_size>32*1024**2:
        raise ValueError("Use a local PNG or JPEG of up to 32 MiB")
    raw=f.read_bytes()
    if not (raw.startswith(b"\x89PNG\r\n\x1a\n") or raw.startswith(b"\xff\xd8\xff")):
        raise ValueError("Only PNG or JPEG reference images are supported")
    with fitz.open(stream=raw,filetype="png" if raw[:1]==b"\x89" else "jpeg") as src:
        p=src[0]
        bounds=p.rect
        # Orient using the source page before cropping. Render on white.
        if bounds.is_empty or bounds.is_infinite:
            raise ValueError("Empty reference")
        rect=fitz.Rect(*area)*fitz.Rect(0,0,1,1).torect(bounds)
        if rect.is_empty or rect.height>rect.width*5 or rect.width<.01:
            raise ValueError("Check crop dimensions")
        with fitz.open() as view:
            page=view.new_page(width=width,height=max(1,round(width*rect.height/rect.width)))
            # An image document is converted to a temporary in-memory PDF only.
            with fitz.open(stream=src.convert_to_pdf(),filetype="pdf") as pdf:
                frame=pdf[0].rect
                box=fitz.Rect(*area)*fitz.Rect(0,0,1,1).torect(frame)
                page.show_pdf_page(page.rect,pdf,0,clip=box)
                return page.get_pixmap(alpha=False,annots=False)


def balance(pix):
    """Describe relative height and tonal coverage at proof width. Never rank styles."""
    if pix.n!=3 or pix.alpha:
        raise ValueError("Use opaque RGB")
    pixels=pix.samples
    try:
        from PIL import Image
    except ImportError:
        from collections import Counter
        bins=Counter((19595*r+38470*g+7471*b+32768)//65536
                     for r,g,b in zip(pixels[::3],pixels[1::3],pixels[2::3]))
        hist=[bins[i] for i in range(256)]
    else:
        hist=Image.frombytes("RGB",(pix.width,pix.height),pixels).convert("L").histogram()
    return dict(width=pix.width,height=pix.height,aspect=round(pix.height/pix.width,4),
                below_luma={str(v):round(sum(hist[:v])/sum(hist),5) for v in (130,210,225,240)})


def compare_field(pages,refs,width,out):
    # Aim for two adjacent figures at screen scale. Do not distort their aspect ratios.
    samples=[("Draft "+str(i+1),row["proof"]) for i,row in enumerate(pages)]
    samples.extend(("Reference "+str(i+1),p) for i,p in enumerate(refs))
    metrics=[dict(name=name,**balance(img)) for name,img in samples]
    (out/"field.json").write_text(json.dumps(metrics,indent=2)+"\n",encoding="utf-8")
    cols=3 if len(samples)%3==0 and width<=740 else 2
    y=10
    slots=[]
    for i in range(0,len(samples),cols):
        for j,(label,pix) in enumerate(samples[i:i+cols]):
            slots.append((label,pix,12+j*(width+16),y))
        y+=max(t.height for k,t in samples[i:i+cols])+39
    with fitz.open() as temp:
        p=temp.new_page(width=(width+16)*cols+8,height=y)
        for name,img,x,top in slots:
            p.insert_text((x,top+10),name+"    /    "+str(img.width)+" px",fontname="hebo",
                          fontsize=10,color=(.18,.26,.32))
            p.insert_image(fitz.Rect(x,top+18,x+width,top+18+img.height),pixmap=img)
        if p.rect.width*p.rect.height<=40_000_000:
            p.get_pixmap().save(str(out/"field.png"))
        temp.save(str(out/"field.pdf"),deflate=True,garbage=4)


def proof(files,out,width=540,references=()):
    out=Path(out)
    if not 200<=width<=2400 or not 1<=len(files)<=6:
        raise ValueError("Choose 1 to 6 drafts and a preview width of 200 to 2400 pixels")
    if out.exists():raise FileExistsError("Use a new proof directory")
    if len(references)>3:raise ValueError("Use up to three reference crops")
    refs=[reference(r,width) for r in references]
    reports=[[] for f in files]
    pages=[inspect(Path(f),width,row) for f,row in zip(files,reports)]
    out.mkdir(parents=True)
    if refs:compare_field(pages,refs,width,out)
    records=[dict(draft=i+1,items=[dict(kind=k,first=a,second=b,x=round(x,3),y=round(y,3)) for k,a,b,x,y in marks]) for i,marks in enumerate(reports)]
    (out/"routes.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    strips=[]
    with fitz.open() as doc:
        for i,row in enumerate(pages):
            top=30
            w,h=row["proof"].width,row["proof"].height
            p=doc.new_page(width=2*w+36,height=h+43)
            for j,label in enumerate(["proof","silhouette","gray"]):
                png=f'{i+1}-{label}.png'
                row[label].save(str(out/png))
                if j<2:
                    left=12+j*(w+12)
                    p.insert_text((left,19),str(i+1)+("    /    Typeset" if j==0 else "    /    Without labels"),
                                  fontname="hebo",fontsize=10,color=(.15,.21,.25))
                    p.insert_image(fitz.Rect(left,top,left+w,top+h),pixmap=row[label])
            strips.append(p.get_pixmap())
            if reports[i]:
                obj=read_payload(files[i])
                scale=w/obj['doc']['width']
                for kind,_,__,x,y in reports[i]:
                    if kind!="limit":
                        p.draw_circle((12+scale*x,top+scale*y),max(w/83,4),color=(.76,.15,.11),width=1.2)
                p.get_pixmap(clip=fitz.Rect(12,top,12+w,top+h)).save(str(out/f"{i+1}-routes.png"))
        doc.save(str(out/"sheets.pdf"),deflate=True,garbage=4)
    W=max(t.width for t in strips)
    H=sum(t.height for t in strips)
    if W*H<45000000:
        canvas=fitz.Pixmap(fitz.csRGB,fitz.IRect(0,0,W,H),False)
        canvas.clear_with(255)
        y=0
        for t in strips:
            t.set_origin(0,y)
            canvas.copy(t,t.irect)
            y+=t.height
        canvas.save(str(out/"compare.png"))
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files",type=Path,nargs="+")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--width",type=int,default=540)
    parser.add_argument("--reference",action="append",default=[],metavar="PNG[@L,T,R,B]",
                        help="A permitted field example, optionally cropped to normalized fractions. Repeat up to thrice.")
    args=parser.parse_args()
    try:print(proof(args.files,args.out,args.width,args.reference))
    except (KeyError,OSError,ValueError,RuntimeError) as e:parser.error(str(e))
