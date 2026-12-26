#!/usr/bin/env python3
"""Blind printed proofs and conservative selection for Research Figure Studio.
Reviewers see only rendered pages and an explicitly supplied method excerpt. Never run project code."""
import argparse, base64, copy, json, math, random, statistics, sys
from pathlib import Path
from hashlib import sha256
from handoff import read_payload, preserved, extract
from editions import project
import drawing as core
core.unpack=lambda x:base64.b64decode(x).decode('latin1')
AXES=['fidelity','innovation','concision','readability','aesthetics']
WEIGHT=[.32,.20,.12,.20,.16]
def read(path):return json.loads(Path(path).read_text(encoding='utf8'))
def sha(data):return sha256(data).hexdigest()
def save(path,body):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not isinstance(body,(str,bytes)):body=json.dumps(body,indent=2,ensure_ascii=False)+'\n'
    with path.open('xb') as stream:stream.write(body if isinstance(body,bytes) else body.encode('utf8'))
def materials(obj):
    d=obj['doc'];res=obj['resources'];fonts=res['faces'];images=res['pictures']
    if len(d['nodes'])>5000 or max(d['width'],d['height'])>4000 or min(d['width'],d['height'])<20:raise ValueError('Review one figure at a time')
    sc=core.render_model(d,fonts)
    return (core.as_pdf(d,sc,fonts,images).encode('latin1'),core.as_svg(d,sc,fonts,images).encode('utf8'),core.layout_review(d,sc))
def fetch(entry):
    p=Path(entry['file'])
    if sha(p.read_bytes())!=entry['hash']:raise ValueError('Source changed after review began')
    o=read_payload(p)
    if entry['frame'] is not None:o['doc']=project(o['doc'],entry['frame'])
    return o
def pack(files,out,method=None,three=False,seed=None,rotate=False):
    import fitz
    if out.exists():raise FileExistsError('Use a fresh review folder')
    if three and len(files)!=1:raise ValueError('Use one three-composition project')
    sources=[]
    for j,f in enumerate(files):
        obj=read_payload(f)
        if three:
            data=obj['doc']['editions'];frames=[data['active']]+[i for i in range(3) if i!=data['active']]
            # The current canvas may include hand work. Never substitute a cached layout for it.
            frames[0]=None
        else:frames=[None]
        for frame in frames:
            sources.append(dict(file=str(f.resolve()),hash=sha(f.read_bytes()),frame=frame,base=not sources))
    if rotate and len(sources)<2:raise ValueError('Rotation needs two or three alternatives')
    if len(sources) not in (1,2,3):raise ValueError('Compare one to three projects')
    if seed is None:random.SystemRandom().shuffle(sources)
    else:random.Random(seed).shuffle(sources)
    lookup={};template={};methodhash=None
    for i,src in enumerate(sources):
        key=chr(65+i);obj=fetch(src);pdf,svg,notices=materials(obj)
        with fitz.open(stream=pdf,filetype='pdf') as book:
            page=book[0]
            for w in [640,1550]:
                z=w/page.rect.width
                if page.rect.height*z>6200:raise ValueError('Verify very tall figures separately')
                b=page.get_pixmap(matrix=fitz.Matrix(z,z),alpha=False).tobytes('png')
                save(out/'review'/f'{key}-{w}.png',b);src['preview'+str(w)]=sha(b)
        lookup[key]=dict(**src,pdf=sha(pdf),issues=notices)
        template[key]=dict(scores={a:None for a in AXES},reading='',evidence='',fix='',blocking=False)
    if method:
        if method.suffix.lower() not in ('.txt','.md'):raise ValueError('Only use a de-identified text excerpt')
        raw=method.read_bytes();raw.decode('utf8');methodhash=sha(raw)
        save(out/'evidence'/'method.txt',raw)
    seal=dict(projects=lookup,method=methodhash)
    save(out/'review'/'form.json',template)
    save(out/'review'/'instructions.txt',"""只看匿名缩图和大图。写下每幅图最先看见的操作、下一步和终点，保存到独立的视觉笔记。再看获准的去图文字。勿打开 private 或其他稿件。填写 form.json 副本，保留每个键。
scores 用 1 到 5 的整数，5 最好。fidelity 为方法、创新条件及输出忠实度，innovation 为创新动作能否仅从图上分辨，concision 为信息取舍，readability 为实际阅读顺序与易读性，aesthetics 为整体平衡、图形细节与领域风格。reading 记第一眼读法，evidence 指明正文和图上位置，fix 写具体可定位的修订或保留理由。
图上缺少关键输入、方向错、宣称未经证明的结果等填 blocking=true，注明原因。不要猜测版本。检查同一个样本在何处发生变化。还原最小的边界例子，沿输出反查来源，区分全量、子集、分支和训练阶段的去向。
用一个反例检验图中真正排除了什么，指出用于判别的局部。沿线追至实际读出或使用处。拒绝与接受是否画成同一条路，定义是否误接为实际运算，摘要是否删去决定结论的条件？对看起来很顺但无法读出新动作的稿件降低 innovation。示意数值不可独立核验时写明缺失的量。未经原文核对不能填写忠实度，也不能直接转为发布件。
""")
    if rotate:
        # A Latin square. Each proposal occurs exactly once under each letter.
        # A reviewer only needs their own folder and the separately released text.
        labels=list(lookup)
        turns=list(range(len(labels)))
        rng=random.SystemRandom() if seed is None else random.Random(seed)
        rng.shuffle(turns)
        order=labels[:];rng.shuffle(order)
        seal['rotation']={}
        for j,i in enumerate(turns,1):
            mapping=dict(zip(labels,order[i:]+order[:i]))
            where=out/'readers'/str(j)/'review'
            for name in ('instructions.txt','form.json'):
                save(where/name,(out/'review'/name).read_bytes())
            for letter,original in mapping.items():
                for w in (640,1550):
                    save(where/f'{letter}-{w}.png',(out/'review'/f'{original}-{w}.png').read_bytes())
            seal['rotation'][str(j)]=mapping
    save(out/'private'/'seal.json',seal)
    return lookup
def checked(data,keys):
    if set(data)!=set(keys):raise ValueError('Review must cover every blinded proof')
    for key,r in data.items():
        s=r['scores']
        if set(s)!=set(AXES) or any(type(x)!=int or not 1<=x<=5 for x in s.values()):raise ValueError('Rate each axis from 1 to 5')
        if type(r.get('blocking'))!=bool or any(not isinstance(r.get(k),str) or not r[k].strip() for k in ['reading','evidence','fix']):
            raise ValueError('Document reading, evidence, concrete fix and any blocking error for '+key)
def decide(rows,baseline,hard=None,rotate=False):
    """One blocking objection needs resolution. Do not trade lost fidelity for polish."""
    hard=hard or {}
    result={}
    for row in rows:checked(row,rows[0])
    for k in rows[0]:
        scores=[statistics.mean(r[k]['scores'][a] for r in rows) for a in AXES]
        objections=sum(r[k]['blocking'] for r in rows)
        result[k]=dict(scores=[round(x,3) for x in scores],weighted=round(sum(x*w for x,w in zip(scores,WEIGHT)),3),
             objections=objections,blocked=bool(objections or scores[0]<3 or hard.get(k)),technical=hard.get(k,[]),
             fixes=[r[k]['fix'] for r in rows])
    winner=None;prior=result[baseline];why=''
    ok=[k for k,r in result.items() if not r['blocked']]
    if not ok:why='尚有科学或排版疑点，先修订并复核'
    elif prior['blocked']:
        winner=max(ok,key=lambda k:(result[k]['scores'][0],result[k]['weighted']))
        why='先排除未解决的科学或排版错误'
    else:
        better=[k for k in ok if result[k]['scores'][0]>=prior['scores'][0] and
              result[k]['scores'][3]>=prior['scores'][3] and
              result[k]['scores'][1]>=prior['scores'][1] and result[k]['scores'][4]>=prior['scores'][4] and
              result[k]['weighted']>=prior['weighted']+.10-1e-8]
        winner=max(better,key=lambda k:result[k]['weighted']) if better else baseline
        why='改稿在忠实、创新表达、易读与审美不退步的前提下有清楚增益' if better else '没有满足替换条件的改稿，保留原先较稳妥的一版'
    if rotate:
        # Preserve the previous sound figure on a split, even if one very high
        # mark pulls a challenger's arithmetic mean above the margin.
        def total(r,k):
            return sum(r[k]['scores'][a]*w for a,w in zip(AXES,WEIGHT))
        for k in result:
            gains=[round(total(r,k)-total(r,baseline),4) for r in rows]
            result[k]['pairedGain']=gains
            result[k]['support']=sum(g>0 for g in gains)
        if winner is not None and winner!=baseline and not prior['blocked']:
            eligible=[k for k in better if result[k]['support']>len(rows)/2]
            if eligible:winner=max(eligible,key=lambda k:result[k]['weighted'])
            else:
                winner=baseline
                why='换位后未过半数读者支持，暂留原稿'
    return dict(chosen=winner,baseline=baseline,reason=why,assessments=result)

def rotated_votes(folder,data,reviews):
    entries=data['projects'];letters=set(entries)
    rotation=data['rotation'];votes=[]
    keys=[str(i+1) for i in range(len(entries))]
    paths=[folder/'readers'/i/'vote.json' for i in keys]
    if (set(rotation)!=set(keys) or any(set(r)!=letters or set(r.values())!=letters for r in rotation.values())
        or any({row[k] for row in rotation.values()}!=letters for k in letters)):
        raise ValueError('Every drawing must visit every position')
    if reviews and (len(paths)!=len(reviews) or {p.resolve() for p in paths}!={p.resolve() for p in reviews}):
        raise ValueError('Each reader must save their own readers/N/vote.json')
    slots={k:[] for k in letters}
    for code,path in zip(keys,paths):
        raw=read(path);checked(raw,entries)
        row={}
        for name,canonical in rotation[code].items():
            for w in (640,1550):
                p=path.parent/'review'/f'{name}-{w}.png'
                if sha(p.read_bytes())!=entries[canonical]['preview'+str(w)]:
                    raise ValueError('Rotated proof changed')
            row[canonical]=raw[name]
            slots[name].append(sum(raw[name]['scores'][a]*w for a,w in zip(AXES,WEIGHT)))
        votes.append(row)
    return paths,votes,{k:round(statistics.mean(slots[k]),3) for k in sorted(slots)}
def settle(folder,reviews,out):
    if out.exists():raise FileExistsError('Use a fresh result folder')
    data=read(folder/'private'/'seal.json');entries=data['projects']
    if data.get('method') and sha((folder/'evidence'/'method.txt').read_bytes())!=data['method']:raise ValueError('Method changed')
    if not data.get('method'):raise ValueError('A decision needs a de-identified method excerpt. Without it use visual review only.')
    rotated='rotation' in data
    if rotated:reviews,votes,slots=rotated_votes(folder,data,reviews)
    else:
        if not reviews:raise ValueError('Provide at least one review')
        votes=[read(p) for p in reviews]
    if len(set(p.resolve() for p in reviews))!=len(reviews):raise ValueError('One vote per review')
    for row in votes:checked(row,entries)
    ref=next(k for k,v in entries.items() if v['base']);base=fetch(entries[ref]);hard={}
    for k,v in entries.items():
        for w in [640,1550]:
            if sha((folder/'review'/f'{k}-{w}.png').read_bytes())!=v['preview'+str(w)]:raise ValueError('Proof changed')
        o=fetch(v);pdf,_,notices=materials(o)
        if sha(pdf)!=v['pdf']:raise ValueError('Render changed')
        hard[k]=[r for r in notices if r[1] in ('glyph','anchor','hidden','bounds','touch','wire','short')]
        cues=o['doc'].get('editions',{}).get('reading',[])
        if cues:
            s=core.render_model(o['doc'],o['resources']['faces'])
            hard[k]+=[r for r in core.reading_review(o['doc'],s,cues) if r[1]=='missing']
        hard[k]+=[['author','changed',x] for x in preserved(base,o)]
        hard[k]+=[[key,'missing inputs',need] for key,need in core.operator_inputs(o['doc']).items() if need]
        # A popular drawing cannot erase an explicit equation or silently reroute an arrow.
        from preflight import validate
        recorded=validate(o['doc'],emit=lambda *args:None)
        hard[k]+=[[r['ids'],r['view']+' '+r['code'],r['warning']] for r in recorded
                  if not r['literal'] and (r['code']!='input' or r['view']!='active')]
    result=decide(votes,ref,hard,rotated);k=result['chosen']
    if rotated:result['positionMeans']=slots
    result['ballots']=[sha(p.read_bytes()) for p in reviews]
    save(out/'decision.json',result)
    if not k:return result
    obj=fetch(entries[k]);doc=obj['doc'];r=obj['resources'];ed=obj.get('authorEdits',{})
    review=dict(scores=result['assessments'][k]['scores'],summary=result['reason'],readers=len(votes),digest=entries[k]['pdf'])
    if rotated:review['rotated']=True
    doc['reviewRecord']=review
    if 'editions' in doc:
        data=doc['editions'];data['review']=review;data['selection']=data['active'];data['reason']=result['reason']
    pdf,svg,notices=materials(obj)
    if sha(pdf)!=entries[k]['pdf']:raise ValueError('Decision metadata changed print content')
    from build import template,safe_json,python_source,BANNER
    frame=template()
    save(out/'Figure.html',frame.replace(BANNER,safe_json(obj)))
    save(out/'Figure.py',python_source(doc,r,ed,frame))
    save(out/'Figure.pdf',pdf);save(out/'Figure.svg',svg)
    extract(obj,out/'source')
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='task',required=True)
    b=s.add_parser('pack');b.add_argument('files',type=Path,nargs='+')
    b.add_argument('--out',type=Path,required=True);b.add_argument('--method',type=Path)
    b.add_argument('--three',action='store_true');b.add_argument('--seed',type=int)
    b.add_argument('--rotate',action='store_true',help='Give each drawing every display position. Distribute readers/N/review separately.')
    f=s.add_parser('decide');f.add_argument('folder',type=Path);f.add_argument('reviews',type=Path,nargs='*');f.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.task=='pack':
        d=pack(a.files,a.out,a.method,a.three,a.seed,a.rotate);print(len(d),'proofs.',a.out/('readers' if a.rotate else 'review'))
    else:
        r=settle(a.folder,a.reviews,a.out);print(r['chosen'],r['reason'])
        if r['chosen'] is None:sys.exit(2)
if __name__=='__main__':main()
