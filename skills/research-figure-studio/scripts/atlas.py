#!/usr/bin/env python3
"""Measure authorised reference figures locally, then retrieve by action and composition.
No HTTP calls. No target split or paper text is embedded in a portable profile."""
import argparse, collections, hashlib, html, io, json, math, re, statistics, zipfile
from pathlib import Path

CLASSES={
    'agent_reasoning':'智能体与推理', 'generative_learning':'生成式学习',
    'vision_perception':'视觉与感知','science_applications':'科学应用','all':'跨领域'
}
CHANNELS=('ratio','white','ink','color','vivid','tx','ty','edge')
CUES={
 'trace':'trajectory rollout path reasoning step tree search reasoning policy branch reward decision state 轨迹 推理 树 决策 分叉 反馈',
 'correspond':'alignment correspondence match projection multi-view anchor coordinate cross-view mapping fusion 配对 投影 多视角 融合 匹配 对齐',
 'intervene':'residual difference offset correction subtraction ablation denoise denoising revise noise difference 残差 去噪 噪声 校正 干预',
 'route':'mask gather sample retrieve gate select token routing top-k prune scoring sample rank 采样 筛选 掩码 路由 排名 检索',
 'iterate':'iteration recurrent feedback diffusion cyclic alternating loop refinement updated update 迭代 反馈 循环 扩散',
 'contrast':'pairteacher contrastive teacher student shared comparison asymmetry positive negative reconstruction 共享 并行 对比 师生 蒸馏',
 'spatial':'surface graph point cloud volume shape pose voxel space topology depth mesh 空间 拓扑 三维 点云 深度 网格',
 'sequence':'temporal frame video series signal sliding history window recurrent causal time 时间 时序 序列 窗口 视频'
}
def words(s):
    t=re.findall(r'[a-z][a-z0-9]+|[\u4e00-\u9fff]+',s.lower())
    return [v[:-1] if v.endswith("s") and len(v)>4 else v for w in t for v in
           ([w] if w.isascii() or len(w)<3 else [w[i:i+2] for i in range(len(w)-1)]) if v not in
           'the and about our this that from with for can have has also using which these method proposed figure model framework are over shows when than then such each where only those given their more both all into while will'.split()]
def tags(s):
    pool=set(words(s))
    return [key for key,v in CUES.items() if pool.intersection(words(v))]
def save(p,data):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def digest(b):return hashlib.sha256(b).hexdigest()
def validate(r):
    if r.get('split') not in ('ref','reference','local') or re.match(r'(?i)^test[_-]',str(r.get('id',''))):
        raise ValueError('Use only explicitly designated reference records')
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,90}',r.get('id','')):raise ValueError('Invalid reference ID')
    if r['id'] in ('.','..'):raise ValueError('Invalid ID')
def sources(p):
    if p.suffix.lower()=='.zip':
        with zipfile.ZipFile(p) as z:
            root='PaperBananaBench/diagram/'
            # Never enumerate unread entries as candidates.
            for r in json.loads(z.read(root+'ref.json')):
                # One published ref.json record spells the split "re f".
                if r.get('split')=='re f' and r['id'].startswith('ref_'):r['split']='ref'
                validate(r)
                f=root+r['path_to_gt_image']
                try:im=z.read(f)
                except KeyError:im=z.read(f.encode().decode('cp437'))
                yield dict(id=r['id'],category=r['category'],split='ref',
                           title=Path(f).stem.replace('_diagram',''),caption=r['visual_intent']),im
    else:
        for r in read(p):
            validate(r)
            f=(p.parent/r['file']).resolve()
            if not f.is_relative_to(p.parent.resolve()):raise ValueError('Only local reference images')
            b=f.read_bytes()
            if r.get('sha256') and r['sha256']!=digest(b):raise ValueError('Reference mismatch '+r['id'])
            yield r,b
def measurement(data):
    """Geometry, near-white and accent fractions, detail and whitespace valleys. No scoring of semantics."""
    from PIL import Image
    import numpy as np
    with Image.open(io.BytesIO(data)) as src:
        if src.width*src.height>50000000 or min(src.size)<8:raise ValueError("Unsupported diagram size")
        a=src.convert('RGBA')
        b=Image.new('RGB',a.size,'white');b.paste(a,mask=a.getchannel('A'))
        b.thumbnail((800,540),getattr(Image,'Resampling',Image).LANCZOS)
        rgb=np.asarray(b,dtype='float32')
        l=rgb@[.2126,.7152,.0722]
        spread=rgb.max(2)-rgb.min(2)
        dark=l<155;white=(l>245)&(spread<17)
        chroma=spread>32
        edge=lambda axis:float((np.abs(np.diff(l,axis=axis))>40).mean())
        def gaps(axis):
            # Fraction of interior lines crossing nearly no dark marks.
            m=(l<200).mean(axis=axis);a=max(1,int(len(m)*.075))
            return float((m[a:-a]<.009).mean())
        d=dict(ratio=src.width/src.height,white=white.mean(),ink=dark.mean(),color=chroma.mean(),
               vivid=(spread>95).mean(),tx=gaps(0),ty=gaps(1),edge=(edge(1)+edge(0))/2)
        rgb=rgb[chroma & (l>55)&(l<220)].astype('uint8')
        # Broad hue families, avoiding a single photograph dominating the entire profile.
        palette=[]
        if len(rgb):
            codes=(rgb//32).astype('int32')@[64,8,1]
            for code in np.bincount(codes).argsort()[::-1][:12]:
                points=rgb[codes==code]
                if len(points)<max(4,len(rgb)/100):continue
                c=points.mean(0).astype(int)
                if all(sum((x-y)**2 for x,y in zip(c,old))>54**2 for old in palette):palette.append(list(map(int,c)))
                if len(palette)>=4:break
        return {k:round(float(v),4) for k,v in d.items()},['#%02X%02X%02X'%tuple(c) for c in palette]
def summary(items):
    def pct(vals):
        a=sorted(vals);return [round(a[round((len(a)-1)*p)],4) for p in (.25,.5,.75)]
    rows={k:pct([r['metrics'][k] for r in items]) for k in CHANNELS}
    return dict(n=len(items),ranges=rows,dominant=max(('wide','balanced','tall'),
        key=lambda t:sum(bucket(z['metrics']['ratio'])==t for z in items)))
def bucket(r):return 'tall' if r<1.18 else 'wide' if r>=2.25 else 'balanced'
def learn(src,venue,out,keep=False):
    rows=[];seen=set();ids=set()
    for r,b in sources(src):
        key=r['id'];sha=digest(b)
        if key in ids:raise ValueError('Duplicate ID '+key)
        ids.add(key)
        if sha in seen:continue
        seen.add(sha);m,c=measurement(b)
        t=r.get('title','');a=r.get('caption','')
        path=key+('.png' if b.startswith(b'\x89PNG') else '.jpg')
        rows.append(dict(id=key,sha256=sha,split='ref',category=r.get('category','general'),title=t,
                 caption=a,file=path,metrics=m,swatches=c,actions=tags(t+' '+a)))
        if keep:
            p=out/'local'/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    if not rows:raise ValueError('No authorised images')
    tables={'all':summary(rows)}
    for g in sorted({r['category'] for r in rows}-{'all'}):
        members=[r for r in rows if r['category']==g]
        if len(members)>=3:tables[g]=summary(members)
    fp=digest('\n'.join(sorted(seen)).encode())
    obj=dict(schema=1,venue=venue,sourceDigest=fp,groups=tables,labels={g:CLASSES.get(g,g) for g in tables})
    save(out/'profile.json',obj)
    if keep:save(out/'local'/'index.json',rows)
    return obj
def nearest(rows,text,action='',category='',n=6):
    docs=[collections.Counter(words(r.get('title','')+' '+r.get('caption',''))) for r in rows]
    freq=collections.Counter(w for d in docs for w in d)
    q=collections.Counter(words(text));targets=set(words(action));acts=set(tags(action or text[:3600]))
    def weight(w):return math.log(1+(len(docs)+1)/(freq[w]+1))
    query=set(sorted(freq,key=lambda w:(-weight(w)*math.log(1+q[w]),w))[:40])&set(q)
    ordered=[]
    for r,d in zip(rows,docs):
        validate(r)
        common=(targets|query)&set(d)
        matched=set(r.get('actions',tags(r.get('caption',''))))&acts
        if not common and not matched:continue
        score=sum((2.2 if t in targets else 1)*weight(t)*(1+.16*math.log(d[t])) for t in sorted(common))
        score=score/(1+.004*len(d))+.8*len(matched)+(1.3 if category and r['category']==category else 0)
        ordered.append(dict(id=r['id'],score=round(score,3),matched=sorted(common,key=lambda t:(t not in targets,-weight(t),t))[:8],
                           actions=sorted(matched),file=r['file'],category=r['category'],metrics=r.get('metrics',{}),swatches=r.get('swatches',[])))
    # A strong near-neighbour plus structurally different treatments of the same action.
    ordered.sort(key=lambda r:(-r['score'],r['id']))
    selected=[];seen=collections.Counter()
    def shape(x):return bucket(x['metrics'].get('ratio',2))
    while ordered and len(selected)<n:
        top=max(ordered,key=lambda r:r['score']/(1+.22*seen[shape(r)]))
        ordered.remove(top);selected.append(top);seen[shape(top)]+=1
    return selected
def gallery(dest,index,results):
    import os
    from urllib.parse import quote
    esc=html.escape
    content="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>画法对读</title><style>body{margin:4vw;font:15px/1.6 system-ui;color:#253343}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(470px,100%),1fr));gap:26px}
    img{object-fit:contain;width:100%;height:300px}article{border-top:1px solid #aab6c2;padding-top:12px}small{color:#286567}i{display:inline-block;width:30px;height:12px}p{margin:8px 0}</style>
    <h1>画法对读</h1><p>先看同一动作怎样被表达，再看另一种构图。点图检查原始资料。借鉴关系和分组，不照搬版面。</p><main>"""
    for r in results:
        path=(index.parent/r['file']).resolve()
        if not path.is_relative_to(index.parent.resolve()):raise ValueError('Image must stay in reference folder.')
        url=quote(os.path.relpath(path,dest.parent))
        content+=f'<article><small>{esc(r["id"])}　{esc(CLASSES.get(r["category"],r["category"]))}</small><a href="{url}"><img src="{url}" alt="参考图"></a>'
        content+='<p>'+esc(' · '.join(r['matched']+r['actions']))+'</p>'+''.join('<i style="background:'+c+'"></i>' for c in r['swatches'] if re.fullmatch('#[0-9A-F]{6}',c))+'</article>'
    save(dest,content+'</main></html>')
def browse(index,profile,out):
    import os
    from urllib.parse import quote
    data=read(profile);items=read(index);rows=[]
    notes=read(Path(__file__).resolve().parents[1]/'studio'/'readings.json')
    for r in items:
        validate(r);source=(index.parent/r['file']).resolve()
        if not source.is_relative_to(index.parent.resolve()) or source.suffix.lower() not in ('.jpg','.jpeg','.png'):
            raise ValueError('Reference files must stay in the curated local directory')
        if digest(source.read_bytes())!=r['sha256']:raise ValueError('Reference changed. Learn from the approved set again.')
        item=dict(r,file=quote(os.path.relpath(source,out.parent)))
        note=notes.get(r['id'],{})
        if note and r['sha256']==note['sha256']:
            item['note']=note
            item['actions']=list(dict.fromkeys(note['tags']+r['actions']))
        rows.append(item)
    if digest('\n'.join(sorted(r['sha256'] for r in items)).encode())!=data['sourceDigest']:
        raise ValueError('Use the profile from the same local image index')
    doc=dict(venue=data['venue'],labels=data['labels'],rows=rows)
    tpl=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    body=json.dumps(doc,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    save(out,tpl.replace('__ATLAS_DATA__',body))
    return len(rows)

def parse():
    parser=argparse.ArgumentParser(description=__doc__)
    cmd=parser.add_subparsers(dest='action',required=True)
    l=cmd.add_parser('learn');l.add_argument('source',type=Path);l.add_argument('--venue',required=True);l.add_argument('--out',type=Path,required=True)
    l.add_argument('--keep-local',action='store_true',help='Keep reference originals and search index locally, outside shared skill')
    q=cmd.add_parser('find');q.add_argument('index',type=Path);q.add_argument('paper',type=Path)
    q.add_argument('--mechanism',default='');q.add_argument('--domain',default='');q.add_argument('--limit',type=int,default=6)
    q.add_argument('--out',type=Path,required=True)
    v=cmd.add_parser('browse');v.add_argument('index',type=Path);v.add_argument('--profile',type=Path,required=True);v.add_argument('--out',type=Path,required=True)
    m=cmd.add_parser('measure');m.add_argument('image',type=Path)
    return parser.parse_args()
if __name__=='__main__':
    a=parse()
    if a.action=='learn':
        p=learn(a.source,a.venue,a.out,a.keep_local);print(p['venue'],p['groups']['all']['n'],p['sourceDigest'])
    elif a.action=='browse':print('Local references',browse(a.index,a.profile,a.out))
    elif a.action=='measure':print(measurement(a.image.read_bytes()))
    else:
        if a.paper.suffix.lower()=='.pdf':
            from discover import read_text
            body=read_text(a.paper)
        else:body=a.paper.read_text(encoding='utf-8-sig')
        hits=nearest(read(a.index),body,a.mechanism,a.domain,max(1,min(a.limit,24)))
        save(a.out/'matches.json',hits);gallery(a.out/'index.html',a.index,hits)
        print('\n'.join(r['id']+'  '+', '.join(r['matched']+r['actions']) for r in hits) or 'No relevant references')
