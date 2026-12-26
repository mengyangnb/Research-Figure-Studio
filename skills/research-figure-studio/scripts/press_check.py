"""Local proof of type, tonal balance and low-ink bands. Diagnostic only, never a quality score."""
from pathlib import Path
import argparse,json,sys,html,io,copy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'studio'))
from handoff import read_payload
from editions import project
from critic import materials
import atlas

def ledger(arr,points):
    # The retained range matches the interior crop used for the reference atlas.
    trim=max(1,int(len(arr)*.075))
    mask=arr[trim:-trim]<.009
    runs=[];start=None
    for i,empty in enumerate([*mask,False]):
        at=trim+i
        if empty and start is None:start=at
        if not empty and start is not None:
            # Report only contiguous breaks comparable to a normal printed label.
            scale=points/len(arr);size=(at-start)*scale
            if size>=8 and start>trim and at<len(arr)-trim:
                runs.append(dict(start=round(start*scale,2),end=round(at*scale,2),pt=round(size,2)))
            start=None
    return sorted(runs,key=lambda g:-g['pt'])

def sample(source,muted,width,height):
    import numpy as np
    from PIL import Image
    def read(a):
        with Image.open(io.BytesIO(a)) as img:
            if img.width*img.height>50000000:raise ValueError('Keep the proof within 50 MP')
            img=img.convert("RGB")
            img.thumbnail((800,540),getattr(Image,'Resampling',Image).LANCZOS)
            return np.asarray(img,dtype=np.float32)
    rgb=read(source);other=read(muted)
    if rgb.shape!=other.shape:raise ValueError('Proof and no-label view must have the same extent')
    lum=rgb@[.2126,.7152,.0722]
    changed=np.max(np.abs(other-rgb),axis=2)>30
    ink=lum<200
    return dict(metrics=atlas.measurement(source)[0],
       x=ledger(ink.mean(axis=0),width),y=ledger(ink.mean(axis=1),height),
       labelChange=round(float(changed.mean()),4),
       labelShare=round(float((changed&ink).sum()/max(1,ink.sum())),4))

def proof(obj,index,work):
    """Render the actual native composition twice, without mutating a project."""
    import fitz
    doc=obj['doc'];w,h=doc['width'],doc['height']
    if not 20<=min(w,h)<=max(w,h)<=4000:raise ValueError('Use a single paper illustration')
    out={}
    for name in ['proof','mute']:
        d=copy.deepcopy(doc)
        if name=='mute':
            for n in d['nodes']:
                if n['kind']=='label':n['hidden']=True
        pdf=materials(dict(doc=d,resources=obj['resources']))[0]
        with fitz.open(stream=pdf,filetype='pdf') as book:
            p=book[0];z=min(1600/w,1080/h)
            out[name]=p.get_pixmap(matrix=fitz.Matrix(z,z),alpha=False).tobytes('png')
            (work/(str(index)+'-'+name+'.png')).write_bytes(out[name])
    m=sample(out['proof'],out['mute'],w,h)
    with fitz.open() as file:
        p=file.new_page(width=w,height=h)
        p.insert_image(p.rect,stream=out['proof'])
        for key,tint in [('y',(.75,.18,.31)),('x',(.03,.43,.51))]:
            for r in m[key][:4]:
                rect=fitz.Rect(0,r['start'],w,r['end']) if key=='y' else fitz.Rect(r['start'],0,r['end'],h)
                p.draw_rect(rect,width=.5,fill=tint,color=tint,fill_opacity=.155,stroke_opacity=.54)
        p.get_pixmap(matrix=fitz.Matrix(z,z),alpha=False).save(str(work/(str(index)+'-bands.png')))
    return dict(index=index,width=w,height=h,**m)

def build(src,work,index=None,method=None,mechanism='',category=''):
    src=Path(src);work=Path(work)
    obj=read_payload(src);doc=obj['doc']
    data=doc.get('editions');items=[]
    choices=[None]
    if data and doc['width']==data['width'] and not doc.get('publication',{}).get('at'):
        choices=list(range(len(data['frames'])))
    if len(choices)>3:raise ValueError('Expected no more than three drafts')
    work.mkdir(parents=True,exist_ok=False)
    for i in choices:
        d=doc if i is None or i==data['active'] else project(doc,i)
        z=proof(dict(doc=d,resources=obj['resources']),len(items)+1,work)
        z['name']='当前印刷稿' if i is None else data['frames'][i]['name']
        z['active']=i is None or i==data['active']
        items.append(z)
    summary=work/'pressure.json'
    summary.write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    def card(x):
        i=x['index'];m=x['metrics']
        row=lambda label,v:f'<span>{label} <b>{v:.1%}</b></span>'
        bars='　'.join(s+' '+('、'.join(str(u['pt']) for u in x[k][:4])+' pt' if x[k] else '无') for k,s in [('y','横向'),('x','纵向')])
        return '<article><h2>'+str(i)+'　'+html.escape(x['name'])+('　·　当前' if x['active'] else '')+'</h2><a href="'+str(i)+'-proof.png"><img alt="印刷校样" src="'+str(i)+'-proof.png"></a><aside>'+row('近白',m['white'])+row('显色',m['color'])+row('暗色',m['ink'])+row('文字相关深色笔画',x['labelShare'])+'</aside><img alt="稀疏带 仅供核对" src="'+str(i)+'-bands.png"><p>'+bars+'</p><img alt="去字后的示意对象" src="'+str(i)+'-mute.png"></article>'
    text="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>印刷版面复查</title><style>
    body{margin:3%;font:15px/1.65 system-ui;color:#21393d;background:#f6f8f7}
    h1{font-size:24px}h2{font-size:16px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:18px}
    p{max-width:92em}a{color:#126866}img{display:block;width:100%}article{padding:18px;background:white;border:1px solid #dbe4e2;border-radius:8px;min-width:0}
    aside,p{font-size:13px;color:#486064}aside{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0 20px}b{color:#17655f}
    .neighbors{margin-top:24px}.neighbors h3{font-size:14px}.compareProof{display:grid;gap:18px;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr)}
    .compareProof p{overflow-wrap:anywhere}@media(max-width:1080px){.compareProof{display:flex;flex-direction:column}}
    </style><h1>同栏宽版面复查</h1><p>依次看全图、稀疏带和去字稿。玫红为横向，蓝绿为纵向。仅提示图内连续至少 8 pt、每行或列深色像素低于 0.9% 的区域。文字相关深色笔画指隐藏原生标签后发生明显变化的深色像素占比。浅色区域仍可能承载数据，图片中的标签不会被擦除。没有固定达标线。</p><main>"""
    comparison=''
    if index:
        import neighbors
        comparison=neighbors.compare(work,items,index,method,mechanism,category)
    (work/'index.html').write_text(text+''.join(card(q) for q in items)+'</main>'+comparison+'</html>',encoding='utf8')
    return items

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('figure',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--atlas',type=Path,help='Local reference index.json. Never point at test data.')
    ap.add_argument('--method',type=Path,help='Local de-identified text for reference retrieval')
    ap.add_argument('--mechanism',default='',help='Actions that should be visible at first reading')
    ap.add_argument('--category',default='')
    opt=ap.parse_args()
    if opt.atlas and not (opt.method or opt.mechanism):ap.error('Supply --mechanism or --method with --atlas')
    try:
        for x in build(opt.figure,opt.out,opt.atlas,opt.method,opt.mechanism,opt.category):
            print(x['name'],'label share',x['labelShare'],'horizontal',x['y'][:2],'vertical',x['x'][:2])
    except (KeyError,OSError,ValueError,RuntimeError,ImportError) as e:ap.error(str(e))
