#!/usr/bin/env python3
"""Review authorized figure regions at equal print width, without copying PDF pages or attachments."""
import argparse
import json
from pathlib import Path
import re
import math
import fitz

def region(raw, page):
    """Coordinates are visible page points, as in get_pixmap()."""
    if raw is None:
        return page.rect
    if not isinstance(raw, list) or len(raw) != 4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in raw):
        raise ValueError('Use four finite coordinates in page points')
    r = fitz.Rect(raw)
    if r.is_empty or not page.rect.contains(r) or min(r.width,r.height) < 1:
        raise ValueError('Crop must be inside the page')
    return r

def sources(page, area, width_mm):
    bins = {}
    for entry in page.get_image_info(hashes=True):
        visible = fitz.Rect(entry["bbox"]) * page.rotation_matrix
        if (visible & area).is_empty:
            continue
        key = (entry['width'],entry['height'],entry['digest'])
        a,b,c,d,_,_=entry['transform']
        physical = width_mm / 25.4 / area.width
        ppi = min(entry['width']/max(1e-9,math.hypot(a,b)*physical),
                  entry['height']/max(1e-9,math.hypot(c,d)*physical))
        placement = dict(box=[round(v,2) for v in visible],ppi=round(ppi,1))
        bins.setdefault(key,[]).append(placement)
    return [dict(asset=i+1,pixels=list(key[:2]),uses=len(placements),placements=placements)
            for i,(key,placements) in enumerate(bins.items())]

def read_one(item, base, width_mm, px):
    path = base / item['pdf']
    page_no = item.get('page',1)
    if type(page_no) is not int or page_no<1:
        raise ValueError('Page numbers start at 1')
    with fitz.open(path) as src:
        if not src.is_pdf or page_no>len(src):
            raise ValueError('Expected a PDF and a valid page')
        page=src[page_no-1]
        if len(src)>1 and (not item.get('box') or 'page' not in item):
            raise ValueError('Select a page and figure box for each multi-page manuscript')
        area=region(item.get("box"),page)
        if not .10 <= area.height/area.width <= 5:
            raise ValueError('Check crop aspect ratio')
        caption=item.get('caption','')
        if not isinstance(caption,str):raise ValueError('Caption must be plain text')
        if 'caption_box' in item:
            if caption or not item.get('caption_box'):
                raise ValueError('Supply either a caption or a caption_box')
            cap=region(item['caption_box'],page)
            if cap.intersects(area):
                raise ValueError('Keep the caption separate from the figure area')
            caption=page.get_text('text',clip=cap*page.derotation_matrix,sort=True)
        caption=re.sub(r'\s+',' ',re.sub(r'(?<=[a-z])-\n(?=[a-z])','',caption)).strip()
        caption=re.sub(r'^(?:Fig(?:ure)?\.?\s*\d+|图\s*\d+)[.:：\s]+','',caption,flags=re.I)
        pics=sources(page,area,width_mm)
        result=dict(label=item['label'],page=page_no,box=list(area),
                    at_width_mm=width_mm,height_mm=round(width_mm*area.height/area.width,2),
                    images=sum(a['uses'] for a in pics),distinct_rasters=len(pics),
                    repeated=[a['asset'] for a in pics if a['uses']>1],assets=pics)
        if caption:
            result['caption']=dict(words=len(re.findall(r"[a-zA-Z0-9]+(?:[’'-][a-zA-Z0-9]+)*",caption)),
                han=len(re.findall(r"[\u3400-\u9fff]",caption)),text=caption)
        # Rasterize only the requested region. show_pdf_page() can keep unseen source content.
        z=px/area.width
        png=page.get_pixmap(matrix=fitz.Matrix(z,z),clip=area,alpha=False,annots=False).tobytes('png')
        return result,png

def board(rows, width_pt, preview, out):
    pad=12
    heights=[width_pt*(m['box'][3]-m['box'][1])/(m['box'][2]-m['box'][0]) for m,_ in rows]
    length=pad+sum(heights)+(pad+21)*len(rows)
    if length>12000 or length/width_pt*preview*preview>45000000:
        raise ValueError('Split this review into shorter comparisons')
    with fitz.open() as proof:
        page=proof.new_page(width=width_pt+2*pad,height=length)
        y=pad
        for i,((meta,png),height) in enumerate(zip(rows,heights),1):
            page.draw_rect((pad,y+1,pad+2.6,y+12),color=None,fill=(.035,.41,.405))
            label=str(i).zfill(2)+'   '+meta["label"]
            family='hebo' if label.isascii() else 'china-s'
            if page.insert_textbox(fitz.Rect(pad+8,y,pad+width_pt,y+18),label,
                    fontname=family,fontsize=10.1,color=(.06,.16,.21)) < 0:
                raise ValueError('Choose a shorter comparison label')
            y+=21
            page.insert_image((pad,y,pad+width_pt,y+height),stream=png,keep_proportion=False)
            y+=height+pad
        proof.save(str(out/'compare.pdf'),garbage=4,deflate=True)
        zoom=preview/width_pt
        for kind,space in [('thumbnail',fitz.csRGB),('gray',fitz.csGRAY)]:
            page.get_pixmap(matrix=fitz.Matrix(zoom,zoom),colorspace=space).save(str(out/(kind+'.png')))

def caption_proof(rows,width_pt,out,size):
    """Plain-text caption proofs, separated from the uncaptioned comparison."""
    if not any(m.get('caption') for m,_ in rows):return
    pad=12
    font=fitz.Font('tiro')
    with fitz.open() as result:
        for i,(meta,png) in enumerate(rows,1):
            cap=meta.get('caption')
            if not cap:continue
            top=pad+21
            height=width_pt*fitz.Rect(meta['box']).height/fitz.Rect(meta['box']).width
            start=top+height+7
            # Preflight using actual glyph widths, keeping the requested point size.
            # Treat input as plain text, including source fragments. Never invoke TeX.
            def compose(rect):
                writer=fitz.TextWriter(rect)
                overflow=writer.fill_textbox((pad,start,pad+width_pt,rect.y1-2),cap['text'],
                                             font=font,fontsize=size,lineheight=1.25)
                if overflow:raise ValueError('Caption too long for a proof. Inspect the selected text region.')
                return writer
            frame=compose(fitz.Rect(0,0,width_pt+2*pad,14000))
            bottom=math.ceil(frame.text_rect.y1)+pad
            page=result.new_page(width=width_pt+2*pad,height=bottom)
            name=str(i).zfill(2)+'   '+meta['label']
            page.draw_rect((pad,pad+1,pad+2.6,pad+12),color=None,fill=(.035,.41,.405))
            page.insert_textbox((pad+8,pad,pad+width_pt,pad+18),name,fontsize=10.1,
                                fontname='hebo' if name.isascii() else 'china-s',color=(.06,.16,.21))
            page.insert_image((pad,top,pad+width_pt,top+height),stream=png,keep_proportion=False)
            compose(page.rect).write_text(page)
            cap['proof_page']=len(result)
            cap['proof_pt']=size
            text=page.get_text('dict',flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)
            cap['proof_lines']=len({round(span['origin'][1],1) for block in text['blocks']
                                    for line in block.get('lines',[]) for span in line['spans']
                                    if span['origin'][1]>=start})
            cap['proof_height_mm']=round((bottom-pad-start)*25.4/72,2)
        if hasattr(result,"subset_fonts"):result.subset_fonts()
        result.save(str(out/'captions.pdf'),garbage=4,deflate=True)


def reuse_proof(rows,out):
    """Overlay numbered, color-coded regions on a *separate* inspection proof."""
    palette=['#B53055','#007B71','#AE5B00','#484DAC','#861B88','#267993']
    colors=[tuple(int(v[i:i+2],16)/255 for i in (1,3,5)) for v in palette]
    ink=(.09,.16,.22)
    margin=20
    width=688
    with fitz.open() as proof:
        for i,(meta,png) in enumerate(rows,1):
            assets=[a for a in meta['assets'] if a['uses']>1]
            area=fitz.Rect(meta['box'])
            scale=width/area.width
            height=scale*area.height
            for offset in range(0,len(assets),len(colors)):
                batch=assets[offset:offset+len(colors)]
                top=69
                page=proof.new_page(width=width+2*margin,height=top+height+37)
                label=f"{i:02}   {meta['label']}"
                family='hebo' if label.isascii() else 'china-s'
                page.insert_textbox((margin,10,margin+width-180,42),label,fontname=family,fontsize=11,color=ink)
                page.insert_text((margin+width-151,22),"RASTER REUSE   /   PDF  p. "+str(meta['page']),fontname='hebo',fontsize=9,color=ink)
                page.insert_image((margin,top,margin+width,top+height),stream=png,keep_proportion=False)
                for j,(asset,stroke) in enumerate(zip(batch,colors)):
                    x=margin+115*j
                    pin=str(asset['asset'])
                    tag=f"#{pin}    {asset['uses']} uses"
                    dim=' x '.join(str(v) for v in asset['pixels'])+' px'
                    page.draw_rect((x,33,x+3.5,54),color=None,fill=stroke)
                    page.insert_text((x+9,41),tag,fontsize=9.5,fontname="hebo",color=stroke)
                    page.insert_text((x+9,53),dim,fontsize=8,fontname="helv",color=ink)
                    for place in asset['placements']:
                        r=fitz.Rect(place['box']) & area
                        if r.is_empty:continue
                        b=fitz.Rect(margin+(r.x0-area.x0)*scale,top+(r.y0-area.y0)*scale,
                                    margin+(r.x1-area.x0)*scale,top+(r.y1-area.y0)*scale)
                        page.draw_rect(b,color=(1,1,1),width=2.7)
                        page.draw_rect(b,color=stroke,width=1.55)
                        pw=fitz.get_text_length(pin,fontname="hebo",fontsize=7)+3.6
                        if b.width>pw and b.height>13:
                            page.draw_rect((b.x0,b.y0,b.x0+pw,b.y0+9),color=None,fill=stroke)
                            page.insert_text((b.x0+1.8,b.y0+7),pin,fontname='hebo',fontsize=7,color=(1,1,1))
                page.insert_text((margin,top+height+22),
                                 'Same number = same decoded raster within this crop. Check masks, overlays and the intended use before interpreting.',
                                 fontsize=9,fontname='helv',color=ink)
        if len(proof):proof.save(str(out/'reuse.pdf'),garbage=4,deflate=True)


def run(manifest,out,width_mm=180,thumb=520,caption_pt=8.5):
    manifest=Path(manifest)
    out=Path(out)
    data=json.loads(manifest.read_text(encoding='utf-8'))
    if not isinstance(data,list) or not 1<=len(data)<=8:
        raise ValueError('Supply 1–8 labeled PDF figures')
    if not 40<=width_mm<=400 or not 200<=thumb<=1600:
        raise ValueError('Review width in mm must be 40–400, thumbnail width in pixels 200–1600')
    if not 4<=caption_pt<=40:raise ValueError('Use a caption size of 4–40 pt')
    if out.exists():raise FileExistsError('Use a fresh directory')
    rows=[]
    for item in data:
        if not isinstance(item,dict) or not isinstance(item.get('label'),str) or not item['label'].strip() or not isinstance(item.get('pdf'),str) or not item['pdf'].strip():
            raise ValueError('Each item requires label and pdf')
        rows.append(read_one(item,manifest.parent,width_mm,min(2700,round(width_mm*300/25.4))))
    out.mkdir(parents=True,exist_ok=False)
    board(rows,width_mm*72/25.4,thumb,out)
    caption_proof(rows,width_mm*72/25.4,out,caption_pt)
    reuse_proof(rows,out)
    report={'scope':'Same decoded raster at different placements can mean intentional reuse. '
                     'Masks, crops, transforms and vector overlays may differ. '
                     'Distinct sources do not prove distinct results. Review captions and samples.',
            'figures':[m for m,_ in rows]}
    (out/'review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return report

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('manifest',type=Path)
    cli.add_argument('--out',required=True,type=Path)
    cli.add_argument('--width-mm',type=float,default=180)
    cli.add_argument('--thumb',type=int,default=520)
    cli.add_argument('--caption-pt',type=float,default=8.5,help='Plain caption proof size in points (defaults to 8.5)')
    args=cli.parse_args()
    try:
        for row in run(args.manifest,args.out,args.width_mm,args.thumb,args.caption_pt)['figures']:
            print(row['label'],row['images'],'placements,',row['distinct_rasters'],'unique raster sources.',
                  'Inspect reuse.' if row['repeated'] else '')
    except (OSError,ValueError,RuntimeError) as e:
        cli.error(str(e))
