"""Build alternative native compositions without changing the scientific graph.
Groups move rigidly. Cross-group wires are re-routed around actual label bounds.
Plans describe a different reading order or emphasis, never a new scientific fact."""
import copy, json, math, re, statistics
from pathlib import Path
import drawing as core
from hashlib import sha256
ROOT=Path(__file__).resolve().parent
GEOM='x y w h step align_to align route via a b a_offset b_offset gap'.split()
LOOK='fill stroke shadow color lw lift bold italic'.split()
TITLES=('忠实','创新表达','精简','易读','审美')
def sig(x):return sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def index(doc):return {n['id']:n for n in doc['nodes']}
def owner(port):return port.split('.')[0].split('--')[0]
def center(b):return ((b[2]+b[0])/2,(b[3]+b[1])/2)
def union(bs):return [min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs)]
def merged(scene,ids):return union([scene['groups'][k]['box'] for k in ids])
def area(b):return (b[2]-b[0])*(b[3]-b[1])
def graph(doc):
    """Immutable scientific identity, including sub-object port, direction and label text."""
    return [(n['id'],n['kind'],n.get('parent'),n.get('text'),n.get('hidden',False),
          [n[k].split('.')[0] for k in ('a','b')] if n['kind']=='link' else None,
          n.get('arrow'),n.get('selected'),n.get('parts'),n.get('file')) for n in doc['nodes']]
def clusters(doc,plan):
    nodes=index(doc);group={};blocks={}
    def add(k,target):
        if k not in nodes:raise ValueError('Unknown ID '+k)
        if k in group and group[k]!=target:raise ValueError('Repeated block member '+k)
        group[k]=target
        blocks.setdefault(target,set()).add(k)
    for key,ids in plan['blocks'].items():
        if not re.fullmatch('[A-Za-z][a-zA-Z0-9_-]*',key) or not ids:raise ValueError('Name each non-empty block')
        for k in ids:add(k,key)
    if len(blocks)<3:raise ValueError('Use at least three meaningful units to compose alternatives')
    for k in plan.get('fixed',[]):add(k,'@')
    for _ in range(len(nodes)):
        old=len(group)
        for k,n in nodes.items():
            if k not in group and n.get('parent') in group:add(k,group[n['parent']])
        if old==len(group):break
    for k,n in nodes.items():
        if n['kind']=='link':
            a,b=[group.get(owner(n[p])) for p in ('a','b')]
            if a and a==b:add(k,a)
            elif k in group:raise ValueError('Leave inter-block link out of blocks: '+k)
        elif k not in group:raise ValueError('Include '+k+' in a block or fixed')
        for ref in [n.get('parent')]+[x[0] for x in n.get('align_to',{}).values()]:
            if ref and group.get(k)!=group.get(ref):raise ValueError('Group aligned/parented objects together: '+k)
    return {k:sorted(v) for k,v in blocks.items() if k!='@'},group

def patch(doc,edits):
    nodes=index(doc)
    for key,p in edits.items():
        if key not in nodes or not isinstance(p,dict) or set(p)-set(GEOM+LOOK):
            raise ValueError('Only geometric/style edits of existing objects: '+key)
        n=nodes[key]
        for k,v in p.items():
            if k in ('a','b') and (n['kind']!='link' or not isinstance(v,str) or v.split('.')[0]!=n[k].split('.')[0]):
                raise ValueError('Source, target and sub-part must stay bound: '+key)
            if k in ('w','h') and n['kind']=='image' and abs(p.get('w',n['w'])/p.get('h',n['h'])-n['w']/n['h'])>.001:
                raise ValueError('Preserve image aspect ratio')
            if k in ('x','y','w','h','lw') and (type(v) not in (int,float) or not math.isfinite(v)):
                raise ValueError('Expected finite geometry '+key)
            if k in ('fill','color','stroke','shadow') and v is not None and v not in doc.get('colors',{}) and not re.fullmatch('#[0-9a-fA-F]{6}',v):
                raise ValueError('Use a known role or hex color')
            if k=='align_to' and any(n.get('align_to',{}).get(axis,[None])[0]!=a[0] for axis,a in v.items()):
                raise ValueError('Preserve alignment parents')
            if v is None:n.pop(k,None)
            else:n[k]=copy.deepcopy(v)
    return doc

def relocate(doc,ids,dx,dy):
    for node in doc['nodes']:
        if node['id'] not in ids:continue
        if node['kind']=='link':
            if node.get('via'):node['via']=[[round(u+dx,3),round(v+dy,3)] for u,v in node['via']]
        elif not node.get('parent'):
            for a,d in [('x',dx),('y',dy)]:
                if a not in node.get('align_to',{}):node[a]=round(node.get(a,0)+d,3)

def route(doc,fonts,group,skip):
    """Select orthogonal / slanted wires, inspecting actual segments including corner cases."""
    nodes=index(doc);scene=core.render_model(doc,fonts);groups=scene['groups']
    obstacles=[(k,groups[k]['box'],n['kind']) for k,n in nodes.items()
               if n['kind'] in ('label','grid','image','encoder','vector','rect','dot')
               and not n.get('frameGroup') and not n.get('hidden') and area(groups[k]['box'])<doc['width']*doc['height']*.14]
    xs=[p for p,n in nodes.items() if n['kind']=='link' and p not in group and p not in skip]
    previous=[]
    for k,n in nodes.items():
        if n['kind']=='link' and k not in xs:previous.append(groups[k]['parts'][0]['pts'])
    for key in xs:
        line=nodes[key]
        pair=[owner(line[k]) for k in ['a','b']]
        a,b=[center(groups[k]['box']) for k in pair];dx=b[0]-a[0];dy=b[1]-a[1]
        hor=('e','w') if dx>=0 else ('w','e')
        ver=('s','n') if dy>=0 else ('n','s')
        primary,other=(hor,ver) if abs(dx)>=abs(dy) else (ver,hor)
        opts=[]
        for sides in (primary,other,(primary[0],other[1]),(other[0],primary[1])):
            for how in ['direct','x','y','hv','vh']:
                item={k:v for k,v in line.items() if k not in ('a_offset','b_offset','via')}
                for p,side in zip(('a','b'),sides):item[p]=line[p].split('.')[0]+'.'+side
                item['route']=how;g=dict(parts=[],partbox={},box=[],x=0,y=0,id=key,kind='link');notices=[]
                core.connector(doc,g,item,nodes,groups,notices)
                pts=g['parts'][0]['pts']
                cost=len(notices)*800+len(pts)*3
                for u,v in zip(pts,pts[1:]):
                    cost+=math.dist(u,v)*.12
                    for lab,box,kind in obstacles:
                        if core.segment_hits_label(u,v,box):
                            cost+=600 if kind in ('label','image') else 240 if lab not in pair else 165
                    for path in previous:
                        for x,y in zip(path,path[1:]):
                            if core.crossing_point(u,v,x,y):cost+=48
                for path in previous:
                    for point in (path[0],path[-1]):
                        if min(math.dist(point,pts[0]),math.dist(point,pts[-1]))<1.5:cost+=38
                for side,u,v in [(sides[0],pts[0],pts[1]),(sides[1],pts[-1],pts[-2])]:
                    unit=dict(e=(1,0),w=(-1,0),s=(0,1),n=(0,-1))[side]
                    dot=((v[0]-u[0])*unit[0]+(v[1]-u[1])*unit[1])/max(.001,math.dist(u,v))
                    cost+=300 if dot<.01 else 8*(1-dot)
                opts.append((cost,item,pts))
        _,best,points=min(opts,key=lambda x:x[0])
        line.clear();line.update(best);previous.append(points)

def magnify(doc,factors):
    """Expand the native evidence and registered markers together, without changing label point size."""
    if not isinstance(factors,dict):raise ValueError('magnify maps object IDs to factors')
    nodes=index(doc);kids={}
    for n in nodes.values():kids.setdefault(n.get('parent'),[]).append(n)
    scales={}
    for key,f in factors.items():
        if key not in nodes or nodes[key]['kind'] not in ('grid','image','vector','encoder'):
            raise ValueError('Choose an actual illustration, matrix or sample for magnify: '+str(key))
        if type(f) not in (int,float) or not math.isfinite(f) or f<=0:
            raise ValueError('Positive magnification required')
        work=[nodes[key]]
        while work:
            n=work.pop();i=n['id']
            if i in scales:raise ValueError('Nested or repeated magnifications: '+i)
            if n.get('locked') or n['kind'] in ('path','link'):
                raise ValueError('Position this child and its parent by an explicit patch: '+i)
            if any(set(row)&{'dx','dy','w','h'} for row in n.get('parts',{}).values()):
                raise ValueError('A manually adjusted mark needs explicit positioning: '+i)
            scales[i]=(f,key);work.extend(kids.get(i,[]))
    def mul(x,s):return round(x*s,5)
    for i,(f,root) in scales.items():
        n=nodes[i]
        if i!=root:
            for axis in ('x','y'):
                if axis in n.get('align_to',{}):
                    dep=n['align_to'][axis]
                    if scales.get(dep[0])!=(f,root):raise ValueError('Child aligns outside resized frame: '+i)
                    dep[1]=mul(dep[1],f)
                elif axis in n:n[axis]=mul(n[axis],f)
        for k in ('w','h'):
            if k in n:n[k]=mul(n[k],f)
        if n['kind']=='grid':
            n['gap']=mul(n.get('gap',.55),f)
            if n.get('layers',1)>1:n['step']=mul(n.get('step',1.7),f)
        # Shadow lift, rule weight and type size are physical styles shared across print widths.
    for n in nodes.values():
        if n['kind']!='link':continue
        for side in ('a','b'):
            end=owner(n[side]);offset=side+'_offset'
            if end in scales and offset in n:
                if n.get('locked'):raise ValueError('Connector offset locked: '+n['id'])
                n[offset]=[mul(x,scales[end][0]) for x in n[offset]]

def arrange(base,fonts,plan,blocks,group,v):
    doc=copy.deepcopy(base)
    if 'magnify' in v:
        if set(v['magnify'] if isinstance(v['magnify'],dict) else [])&{k for k,p in v.get('patch',{}).items() if 'w' in p or 'h' in p}:
            raise ValueError('Use either magnify or explicit width and height on an illustration')
        magnify(doc,v['magnify'])
    scene=core.render_model(doc,fonts)
    old={k:merged(scene,ids) for k,ids in blocks.items()}
    if 'rows' in v:
        rows=v['rows'];order=[k for row in rows for k in row]
        if any(not row for row in rows) or sorted(order)!=sorted(blocks):raise ValueError('Each block occurs once in rows')
        gap=v.get('gap',15);margin=v.get('margin',7);y=v.get('top',plan.get('top',8))
        for row in rows:
            w=sum(old[k][2]-old[k][0] for k in row);h=max(old[k][3]-old[k][1] for k in row)
            free=doc['width']-w-margin*2
            if free<max(0,len(row)-1)*4-.1:raise ValueError('Row too wide. Split '+','.join(row)+' or use a manual patch')
            gutter=min(v.get('gutter',41),free/max(1,len(row)-1))
            x=(doc['width']-w-(len(row)-1)*gutter)/2
            for k in row:
                bb=old[k];width=bb[2]-bb[0];delta=v.get('nudge',{}).get(k,[0,0])
                relocate(doc,blocks[k],x-bb[0]+delta[0],y+h/2-center(bb)[1]+delta[1]);x+=width+gutter
            y+=h+gap
        doc['height']=round(y-gap+v.get('bottom',9),3)
    for k,delta in v.get('move',{}).items():relocate(doc,blocks[k],*delta)
    if 'height' in v:doc['height']=v['height']
    patch(doc,v.get('patch',{}))
    if v.get('reroute',True):route(doc,fonts,group,set(v.get('patch',{})))
    if graph(doc)!=graph(base):raise ValueError('Composition changed the scientific graph')
    return doc

def shape(scene,blocks):
    points=[center(merged(scene,ids)) for ids in blocks.values()]
    def side(p,q):
        dx,dy=q[0]-p[0],q[1]-p[1]
        return ('e' if dx>0 else 'w') if abs(dx)>=abs(dy) else ('s' if dy>0 else 'n')
    return ''.join(side(p,q) for i,p in enumerate(points) for q in points[i+1:])
def story_rules(plan):
    rules=plan.get('reading',[])
    if not isinstance(rules,list) or len(rules)>30:raise ValueError("Use a short list of reading cues")
    for item in rules:
        if not isinstance(item,dict) or set(item)-{'name','mark','covers','path','forward','test','sameMark'} or not isinstance(item.get('name'),str) or not item['name'].strip():
            raise ValueError('Name each reading cue')
        if len(item['name'])>96 or type(item.get('forward',False))!=bool:raise ValueError('Use a short name and bool forward')
        if ('path' in item)==bool('mark' in item or 'covers' in item):
            raise ValueError('A cue needs either path or mark plus covers')
        for key in (['path'] if 'path' in item else ['mark','covers']):
            v=item.get(key)
            if not isinstance(v,list) or not (1 if key=='mark' else 2)<=len(v)<=64 or not all(isinstance(k,str) and k for k in v):
                raise ValueError('Reading cue needs valid object IDs in '+key)
        if 'sameMark' in item:
            ids=item['sameMark']
            if not isinstance(ids,list) or not 2<=len(ids)<=12 or not all(isinstance(k,str) and k in item.get('path',[]) for k in ids) or len(set(ids))!=len(ids):
                raise ValueError('Use 2 to 12 distinct visible path IDs for one repeated mark')
        if 'test' in item:
            task=item['test']
            if not isinstance(task,dict) or set(task)-{'ask','answer','show','compare'}:
                raise ValueError('A reading test needs a question, an answer and visible evidence')
            for key,limit in (('ask',148),('answer',264)):
                if not isinstance(task.get(key),str) or not 1<=len(task[key].strip())<=limit:
                    raise ValueError('Use one short reading test '+key)
            for key in ('show','compare'):
                if key=='compare' and key not in task:continue
                ids=task.get(key)
                if not isinstance(ids,list) or not 1<=len(ids)<=8 or not all(isinstance(k,str) and k.strip() for k in ids):
                    raise ValueError('A reading test needs 1 to 8 visible evidence IDs per set')
            ids=task['show']+task.get('compare',[])
            if len(set(ids))!=len(ids):raise ValueError('Distinct reading test objects required')
    return copy.deepcopy(rules)

def checkpoint(doc,rules):
    """Watch only evidence relevant to the reader's question, independent of layout."""
    nodes=index(doc)
    for rule in rules:
        for key in rule.get('sameMark',[]):
            i,sep,sub=key.partition('--')
            n=nodes.get(i,{})
            kind=n.get('kind')
            simple=not sep and kind in ('dot','rect','encoder') and not n.get('frameGroup')
            cell=kind=='grid' and re.fullmatch(r'r[1-9][0-9]*c[1-9][0-9]*',sub)
            mark=kind=='vector' and any(v['id']==sub for v in n.get('marks',[]))
            if not (simple or cell or mark):
                raise ValueError('Specify a visible filled shape, grid cell or vector mark: '+key)
        if 'test' not in rule:continue
        t=rule['test'];watch=[]
        for name in dict.fromkeys(rule.get('path',[])+rule.get('mark',[])+rule.get('covers',[])+t['show']+t.get('compare',[])):
            n=nodes.get(name.split('--')[0])
            if n is None:raise ValueError('Reading cue needs visible objects: '+name)
            fields={k:copy.deepcopy(n[k]) for k in ('kind','parent','text','rows','cols','selected') if k in n}
            if n['kind']=='link':
                fields.update({k:n[k].split('.')[0] for k in ('a','b')})
            watch.append([name,fields])
        t['watch']=watch

def metric(doc,fonts,blocks,profile,focus,reading=None):
    scene=core.render_model(doc,fonts);g=scene['groups'];nodes=index(doc)
    alerts=core.layout_review(doc,scene)
    hints=core.reading_review(doc,scene,reading or [])
    if any(r[1] in ('missing','noFill') for r in hints):raise ValueError('Reading cue needs visible objects: '+str(hints))
    lines=[g[k]['parts'][0]['pts'] for k,n in nodes.items() if n['kind']=='link' and not n.get('hidden')]
    legs=[(p,q,i) for i,pts in enumerate(lines) for p,q in zip(pts,pts[1:])]
    crossed=sum(bool(core.crossing_point(p,q,x,y)) for j,(p,q,i) in enumerate(legs) for x,y,m in legs[j+1:] if i!=m)
    # Occupied article area ignores connectors and large backgrounds.
    cover=set();faces=[]
    for k,n in nodes.items():
        if n.get('hidden') or n['kind'] in ['path','link'] or n.get('frameGroup'):continue
        if n['kind']=='label':faces.extend(t['size'] for t in g[k]['parts'])
        box=g[k]['box']
        if area(box)>doc['width']*doc['height']*.17:continue
        x,y,u,v=[a*(48 if i%2==0 else 30)/(doc['width'] if i%2==0 else doc['height']) for i,a in enumerate(box)]
        cover.update((a,b) for a in range(max(0,int(x)),min(48,math.ceil(u))) for b in range(max(0,int(y)),min(30,math.ceil(v))))
    ratios=profile['ranges']['ratio']
    ratio=doc['width']/doc['height'];density=len(cover)/1440
    detail=round(sum(area(g[k]['box']) for k in focus)/max(1,doc['width']*doc['height']),4)
    stretch=max(0,math.log(ratios[0]/ratio),math.log(ratio/ratios[2]))
    # Control heavy detours and collisions first. Proportions have a small tie-breaking influence.
    hard=sum(row[1] in ('bounds','hidden','anchor','glyph','touch','wire','short') for row in alerts)
    cost=hard*120+(len(alerts)-hard)*2+crossed*1.6+min(6,stretch*4)
    cost+=max(0,.30-density)*18+max(0,density-.86)*12
    travel=sum(math.dist(p,q) for p,q,_ in legs)
    cost+=travel/max(1,len(lines))/doc['width']*6+max(0,len(legs)-len(lines))*.08
    folded=core.port_review(doc,scene)
    cost+=len(folded)*3.0
    cost+=sum({'span':3.0,'far':1.8,'jump':.65,'back':.90}.get(row[1],0) for row in hints)
    return dict(shape=shape(scene,blocks),readingNotes=hints,portNotes=folded,score=round(100-cost,3),hard=hard,alerts=alerts,crossings=crossed,
                ratio=round(ratio,3),coverage=round(density,3),focusArea=detail,medianText=round(statistics.median(faces),2) if faces else 0)
def variant_fields(docs):
    keys={};tables=[index(d) for d in docs]
    for k in tables[0]:
        edits=[key for key in GEOM+LOOK if len({sig(t[k].get(key)) for t in tables})>1]
        if edits:keys[k]=edits
    return [{k:{f:t[k].get(f) for f in fields} for k,fields in keys.items()} for t in tables]
def sync_print(previous,doc,fields):
    """Keep the supplied narrow layout while changing the full-width candidate."""
    if 'publication' not in previous:return
    source=index(previous);target=index(doc);pub=doc["publication"]
    if pub.get("at") or previous["width"]!=pub["widths"][0]:raise ValueError("Restore original print width before switching")
    for k,frame in fields.items():
        for field in frame:
            if field not in GEOM:continue
            pair=pub['fields'].get(k,{}).get(field)
            small=pair[1] if pair else source[k].get(field)
            current=target[k].get(field)
            pub['fields'].setdefault(k,{})[field]=[current,small]
    pub['heights'][0]=doc['height']

def project(doc,i):
    """Restore one recorded edition, applying only the fields that distinguish editions."""
    data=doc['editions'];src=data['frames'][i];other=copy.deepcopy(doc)
    patch(other,src['fields']);other['height']=src['height'];other['editions']['active']=i
    sync_print(doc,other,src['fields'])
    if graph(doc)!=graph(other):raise ValueError('Link bindings have changed. Rebuild compositions')
    return other
def propose(doc,fonts,plan,atlas=None):
    if doc.get('editions'):raise ValueError('Use the author scene to generate fresh plans')
    if doc.get('publication',{}).get('at',0):raise ValueError('Start at full print width')
    atlas=atlas or json.loads((ROOT/'atlas.json').read_text(encoding='utf8'))
    category=plan.get('category','all')
    if category not in atlas['groups']:raise ValueError('Unknown profile category')
    profile=atlas['groups'][category]
    blocks,group=clusters(doc,plan)
    reading=story_rules(plan)
    checkpoint(doc,reading)
    focus=plan.get('focus',[])
    if set(focus)-set(index(doc)):raise ValueError('Unknown focus object')
    records=[]
    def add(d,v):
        m=metric(d,fonts,blocks,profile,focus,reading)
        if any(a[1] in ('glyph','anchor') for a in m['alerts']):raise ValueError('Fix glyph or anchor before comparing')
        records.append((d,dict(name=v['name'][:48],why=v.get('why','')[:200],height=d['height'],metrics=m)))
    add(doc,dict(name=plan.get('name','按数据流'),why=plan.get('why','按主要输入和输出追踪一次变化。')))
    candidates=plan.get('variants')
    if not candidates:
        order=list(blocks)
        candidates=[]
        for i in sorted(range(1,len(order)),key=lambda i:abs(i-len(order)/2)):
            candidates.append(dict(name='先并列再汇合' if i>1 else '入口与展开',why='在 '+order[i]+' 之前换行，入口与下游分层。',rows=[order[:i],order[i:]]))
        candidates.append(dict(name='纵向分解',why='分层核对每个局部发生的动作。',rows=[[k] for k in order]))
        if len(order)>3:
            candidates.append(dict(name='核心居中',why='上下分别放置输入和输出，核心操作居中。',rows=[order[:1],order[1:-1],order[-1:]]))
        choices=[]
        for v in candidates[:10]:
            try:d=arrange(doc,fonts,plan,blocks,group,v)
            except ValueError as exc:
                if 'Row too wide' in str(exc):continue
                raise
            m=metric(d,fonts,blocks,profile,focus,reading)
            choices.append((m['score'],m['shape'],d,v))
        seen={records[0][1]['metrics']['shape']}
        for _,shape_key,d,v in sorted(choices,key=lambda x:-x[0]):
            if shape_key not in seen:
                add(d,v);seen.add(shape_key)
            if len(records)==3:break
        if len(records)<3:raise ValueError('Specify two distinct variants with rows or patch for these blocks')
    else:
        if len(candidates)!=2:raise ValueError('Supply two alternative compositions in addition to the original')
        for v in candidates:add(arrange(doc,fonts,plan,blocks,group,v),v)
    if len({r['metrics']['shape'] for d,r in records})!=3:raise ValueError('Design three distinct spatial relations. Palette and spacing changes do not count.')
    docs,frames=zip(*records)
    for record,edits in zip(frames,variant_fields(docs)):record['fields']=edits
    best=max(range(3),key=lambda i:frames[i]['metrics']['score'])
    chosen=best
    reason='按几何预检推荐，待实际读图'
    if 'choose' in plan:
        chosen=plan['choose'];reason=plan.get('reason','').strip()
        if type(chosen)!=int or chosen not in range(3) or not reason:raise ValueError('Explain the visual choice with reason and a zero-based choose value')
        if frames[chosen]['metrics']['hard']>frames[best]['metrics']['hard']:raise ValueError('Repair the selected layout before overriding the suggestion')
    if chosen:sync_print(doc,docs[chosen],frames[chosen]['fields'])
    meta=dict(schema=1,active=chosen,suggested=best,selection=chosen,reason=reason[:200],width=doc['width'],
              blocks=blocks,frames=list(frames),category=category,focus=focus,reading=reading,
              venue=atlas['venue'],profile=profile,automatic=not bool(plan.get('variants')))
    for source,rec in records:
        print('Composition',rec['name'],'geometry',rec['metrics']['score'],'issues',rec['metrics']['alerts'][:5],'reading',rec['metrics']['readingNotes'][:5],'ports',rec['metrics']['portNotes'][:4])
    for key in list(doc):
        if key not in docs[chosen]:doc.pop(key)
    if chosen:doc.update(docs[chosen])
    doc['editions']=meta
    print('Opened',frames[chosen]['name'],reason)
    return meta
