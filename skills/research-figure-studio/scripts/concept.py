#!/usr/bin/env python3
"""An image model suggests composition only. Export a verified native document with no draft pixels."""
import argparse, base64, copy, hashlib, html, json, math, re, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'studio'))
def load(p):
    def unique(pairs):
        d={}
        for key,v in pairs:
            if key in d:raise ValueError('Duplicate key: '+key)
            d[key]=v
        return d
    return json.loads(p.read_text(encoding='utf-8-sig'),object_pairs_hook=unique)
def save(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:f.write(s if isinstance(s,str) else json.dumps(s,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def brief(spec):
    # Call the host's authorised generator with this public abstract only, never upload a paper.
    fields=['visual','change','keep','forbid']
    if set(spec)-set(fields) or not all(isinstance(spec.get(k),str) and spec[k].strip() for k in fields):
        raise ValueError('Supply four concise, shareable phrases: '+', '.join(fields))
    if len(str(spec))>1500 or re.search(r'(?i)(?:https?://|/Users/|[A-Za-z]:\\|[\w.-]+@[\w.-]+\.)',str(spec)):
        raise ValueError('Remove paths, identifiers or long manuscript text')
    return ('Make an original paper-diagram composition study on white. Use a few precise, individually redrawable marks. '
            'Give the innovative action most visual space. Labels are placeholders. Do not invent measurements, '
            'photographic evidence or model predictions. No authors, affiliations or logos.\n'
            'Scene: '+spec['visual']+'\nChange: '+spec['change']+'\nPreserve: '+spec['keep']+'\nAvoid: '+spec['forbid']+'\n')
def probe(image):
    with Image.open(image) as im:
        if im.format not in ('PNG','JPEG') or im.width*im.height>40000000 or im.getexif().get(274,1)!=1:
            raise ValueError('Use a correctly oriented PNG or JPEG draft')
        return list(im.size),hashlib.sha256(image.read_bytes()).hexdigest(),Image.MIME[im.format]
def guide(image,out,proof=None):
    dims,sig,mime=probe(image)
    def url(b,kind):return 'data:'+kind+';base64,'+base64.b64encode(b).decode('ascii')
    under=url(image.read_bytes(),mime);over=''
    if proof:
        import fitz
        with fitz.open(proof) as doc:
            if len(doc)!=1:raise ValueError('Single-page proof expected')
            page=doc[0];k=dims[0]/page.rect.width
            if abs(page.rect.height*k-dims[1])>2:raise ValueError('Widths and heights must match before overlay')
            over=url(page.get_pixmap(matrix=fitz.Matrix(k,k),alpha=False).tobytes('png'),'image/png')
    s="""<!doctype html><html lang="zh"><meta charset="utf-8"><title>坐标尺 · 私有草案</title>
<style>body{font:15px/1.6 system-ui;color:#213040;background:#f1f4f5;margin:3vw}main{position:relative;margin:20px auto;cursor:crosshair}
img{width:100%;display:block;user-select:none}#proof,#layer{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
input,button{font:inherit}output{font:14px monospace;color:#137469;margin:0 24px}pre{white-space:pre-wrap}header{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
</style><header><b>草案坐标尺</b><output></output><label>矢量校样 <input id="opacity" type="range" min="0" max="100" value="50" @off></label>
<button>撤销末点</button></header>
<main><img alt="仅供构思" draggable="false" src="@under"><img alt="" id="proof" style="opacity:.5" @over>
<svg id="layer" viewBox="0 0 @w @h"></svg></main><p>点选角点、端点或中心。记录原图像素。仅当前页保留草案，重建时使用实际公式和连线。</p><pre></pre>
<script>const img=document.querySelector("main"),pts=[],sel=s=>document.querySelector(s);
function xy(e){const r=img.getBoundingClientRect();return [Math.round((e.clientX-r.x)*@w/r.width),Math.round((e.clientY-r.y)*@h/r.height)]}
function update(){sel("pre").textContent=JSON.stringify({canvas_px:[@w,@h],draft_sha256:"@sig",points:pts},null,1);sel("svg").innerHTML=pts.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="5" stroke="white" stroke-width="1" fill="#C33447"/>').join("")}
img.onmousemove=e=>sel("output").textContent=xy(e).join(" , ")+" px";img.onclick=e=>{pts.push(xy(e));update()};
sel("input").oninput=e=>sel("#proof").style.opacity=e.target.value/100;sel("button").onclick=()=>{pts.pop();update()};update()</script></html>"""
    save(out,s.replace('@w',str(dims[0])).replace('@h',str(dims[1])).replace('@off','' if over else 'disabled')
         .replace('@sig',sig).replace('@under',under).replace('@over','src="'+over+'"' if over else 'hidden'))
def native(plan,draft):
    dims,sig,_=probe(draft)
    if dims!=plan.get('canvas_px') or plan.get('draft_sha256')!=sig:raise ValueError('Measured draft does not match the image')
    doc=copy.deepcopy(plan['scene'])
    if set(doc)-{'title','name','start','colors','sizes','font','nodes','overview','talk'}:raise ValueError('Only native scene fields in a measured concept')
    if 'data:image' in json.dumps(doc).lower():raise ValueError('Keep image data out of the concept scene')
    width=plan['width_pt']
    if type(width) not in (int,float) or not 80<=width<=1600:raise ValueError('Check print width')
    factor=width/dims[0]
    def pt(x):
        if type(x) not in (float,int) or not math.isfinite(x):raise ValueError('Use finite pixel coordinates')
        return round(x*factor,4)
    def pair(x):return [pt(v) for v in x]
    doc.update(width=width,height=pt(dims[1]))
    ids=set();connections={};marks=0
    for n in doc['nodes']:
        key=n['id']
        if key in ids:raise ValueError('Duplicate node ID '+key)
        ids.add(key)
        if n['kind'] not in ('grid','label','rect','encoder','vector','link','dot','path'):
            raise ValueError('No raster layer. Add verified samples as separate sourced objects after reconstruction.')
        if n['kind']=='vector':
            n.setdefault('view',[n['w'],n['h']]);marks+=len(n['marks'])
        elif n['kind']=='link':connections[key]=[n[k].split('.')[0] for k in ['a','b']]
        for k in ('x','y','w','h'):
            if k in n:n[k]=pt(n[k])
        for k in ('points','via'):
            if k in n:n[k]=[pair(v) for v in n[k]]
        for k,a in n.get('align_to',{}).items():n['align_to'][k]=[a[0],pt(a[1])]
    evidence=plan['verified']
    if not evidence.get('required') or not evidence.get('corrections'):
        raise ValueError('Record the indispensable objects and corrections against the method')
    if set(evidence['required'])-ids:raise ValueError('Missing method object')
    if connections!=evidence['edges']:raise ValueError('Check every directed binding against the method map')
    if not any(n['kind']=='label' for n in doc['nodes']) or len(ids)<3:raise ValueError('Rebuild independent objects and live labels')
    return doc,dict(draft_sha256=sig,native=len(ids),vector_marks=marks,directed_bindings=connections,
                    raster_layers=0,checked=evidence['required'],corrections=evidence['corrections'])
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='op',required=True)
    f=s.add_parser('brief');f.add_argument('spec',type=Path)
    g=s.add_parser('guide');g.add_argument('draft',type=Path);g.add_argument('--out',type=Path,required=True);g.add_argument('--proof',type=Path)
    b=s.add_parser('rebuild');b.add_argument('draft',type=Path);b.add_argument('plan',type=Path);b.add_argument('--out',type=Path,required=True)
    b.add_argument('--plans',type=Path)
    a=p.parse_args()
    if a.op=='brief':print(brief(load(a.spec)));return
    if a.op=='guide':
        guide(a.draft,a.out,a.proof);print(probe(a.draft)[:2]);return
    if a.out.exists():raise FileExistsError('Use a fresh output folder')
    obj,remarks=native(load(a.plan),a.draft)
    save(a.out/'scene.json',obj);save(a.out/'audit.json',remarks)
    import build
    build.build(argparse.Namespace(source=a.out/'scene.json',out=a.out/'Figure.html',root=None,name=None,
          select=None,proof=True,allow_substitute=False,font_config=None,plans=a.plans))
if __name__=='__main__':main()
