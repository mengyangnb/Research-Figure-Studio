"""Match a native proof to a related example and a different way to stage the same action."""
from pathlib import Path
import io,math,html,os,json
from urllib.parse import quote
import atlas

def profile(data):
    import numpy as np
    from PIL import Image
    with Image.open(io.BytesIO(data)) as src:
        if src.format not in ('JPEG','PNG') or min(src.size)<8 or src.width*src.height>50000000:
            raise ValueError('Use local reference PNG or JPEG figures below 50 MP.')
        a=src.convert('RGBA')
        b=Image.new('RGB',a.size,'white');b.paste(a,mask=a.getchannel('A'))
        b.thumbnail((800,540),getattr(Image,'Resampling',Image).LANCZOS)
        rgb=np.asarray(b,dtype='float32')
        l=rgb@[.2126,.7152,.0722]
        # Page-normalised distribution of dark marks. Avoid letting a single photo or dark border dominate.
        ink=np.clip((234.-l)/105.,0.,1.)
        small=np.asarray(Image.fromarray(ink.astype('float32')).resize((12,8),getattr(Image,'Resampling',Image).BOX))
        norm=small/(.045+float(small.mean()))
        return (float(src.width/src.height),norm,norm.mean(axis=0),norm.mean(axis=1))

def distance(a,b):
    import numpy as np
    mass,x,y=[float(np.abs(va-vb).mean()) for va,vb in zip(a[1:],b[1:])]
    return .36*min(1.8,abs(math.log(a[0]/b[0])))+.32*mass+.16*x+.16*y

def choose(index,proof,text,mechanism='',category=''):
    index=Path(index)
    records=atlas.read(index)
    if not isinstance(records,list):raise ValueError('Use the local reference index.json')
    catalog={}
    for row in records:
        atlas.validate(row)
        if row['id'] in catalog:raise ValueError('Duplicate ID '+row['id'])
        catalog[row['id']]=row
    ranked=atlas.nearest(records,text,mechanism,category,20)
    target=profile(proof);seen={atlas.digest(proof)};pool=[]
    for hit in ranked:
        r=catalog[hit['id']]
        photo=(index.parent/r['file']).resolve()
        if not photo.is_relative_to(index.parent.resolve()) or photo.suffix.lower() not in ('.jpg','.jpeg','.png'):
            raise ValueError('Only local reference images')
        blob=photo.read_bytes();digest=atlas.digest(blob)
        if r.get('sha256') and r['sha256']!=digest:raise ValueError('Reference mismatch '+r['id'])
        if digest in seen:continue
        seen.add(digest)
        item=profile(blob)
        pool.append(dict(row=r,sha256=digest,path=photo,layout=item,score=hit['score'],
                         common=hit['actions'],distance=distance(item,target)))
    if not pool:return []
    if mechanism and atlas.tags(mechanism):
        exact=[z for z in pool if z['common']]
        if exact:pool=exact
    high=max(x['score'] for x in pool) or 1
    group=[x for x in pool if x['score']>=high*.48]
    first=min(group,key=lambda z:z['distance']+.32*(1-z['score']/high))
    # Contrasting examples must stay relevant. Never substitute an unrelated figure just to fill a slot.
    alt=[r for r in group if r is not first and distance(first['layout'],r['layout'])>.10]
    if not alt:return [first]
    other=max(alt,key=lambda z:min(.9,distance(first['layout'],z['layout']))+.38*z['score']/high)
    return [first,other]

def compare(work,items,index,method=None,mechanism='',category=''):
    text=Path(method).read_text(encoding='utf8') if method else ''
    if not text.strip() and not mechanism.strip():raise ValueError('Supply --mechanism or --method with --atlas')
    active=next(x for x in items if x['active'])
    image=str(active['index'])+'-proof.png'
    proof=(work/image).read_bytes()
    choices=choose(index,proof,text,mechanism,category)
    samples=atlas.read(Path(__file__).resolve().parents[1]/'studio/readings.json')
    facts=[];esc=html.escape
    page=['<section class="neighbors"><h2>与前作同宽对读</h2>']
    if not choices:
        page.append('<p>没有找到可用的相近参考。把机制换成论文里明确的动作再试，或直接选择已核对的前作。</p>')
    else:
        page.extend(['<p>候选按方法用语和动作检索，结合宽高比与深浅分布挑选。只比较画法。先沿同一个对象找出输入与输出，再看画面中央最显眼的东西对应什么操作。</p>',
             '<div class="compareProof"><article><h3>当前稿</h3><a href="'+image+'"><img src="'+image+'" alt="当前稿"></a>',
             '<p>同一尺度下，能否从图形中认出方法改变了哪个对象？</p></article>'])
        for label,r in zip(('相近的组织方式','另一个构图方向'),choices):
            row=r['row'];key=row['id'];sha=r['sha256']
            url=quote(Path(os.path.relpath(r['path'],work.resolve())).as_posix(),safe='/._-')
            reading=samples.get(key,{})
            if reading.get('sha256')!=sha:reading={}
            facts.append(dict(id=key,sha256=sha,role=label,actions=r['common'],distance=round(r['distance'],4)))
            t=row.get('title','').replace('_',' ')
            info='<p>'+esc(reading['lesson'])+' '+esc(reading['watch'])+'</p>' if reading else ''
            page.append('<article><h3>'+label+'　'+esc(key)+'</h3><a href="'+url+'"><img alt="'+esc(key)+'" src="'+url+'"></a>'+
                '<p>'+esc(t)+'</p>'+info+'</article>')
        page.append('</div>')
    page.append('</section>')
    atlas.save(work/'neighbors.json',facts)
    return ''.join(page)
