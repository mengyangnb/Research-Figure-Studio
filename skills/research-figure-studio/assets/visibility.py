"""Trace an occlusion test from a generated terrain to a three-view mean.

Usage: python3 assets/visibility.py <new folder>
All positions, intersections and scalar features are synthetic teaching examples.
No input files, network calls or model outputs. Each colored face is a named path.
"""
from pathlib import Path
import math, json, sys, subprocess
from math import sin,cos,exp,tan,pi
SK=Path(__file__).resolve().parents[1]
if not (SK/'studio'/'illustrate.py').is_file():
    SK=Path.home()/'.codex'/'skills'/'research-figure-studio'
sys.path.insert(0,str(SK/'studio'))
from illustrate import Art

XQ,YQ=.595,.5
COLORS=dict(ink='#182F40',cool='#266B86',blue='#185983',gray='#526B77',pale='#E6F0F4',
            sea='#078274',spruce='#09665D',fog='#DBF1EA',line='#92AFBA',coral='#B94C25',
            rust='#B04224',sand='#F8E5D7',berry='#B11950',white='#FFFFFF',muted='#B6CAD2')
# A camera lies on the line passing through q, at the indicated left/right x.
# The mean is in feature space. View A samples the occluder, not the point q.
CAMERAS=[('A',.018,21,2),('B',.315,58,9),('C',.97,41,5)]

def elevation(x,y):
    z=.019
    z+=.268*exp(-.5*(((x-.277-.061*sin(6*(y-.52)))/.081)**2+((y-.52)/.229)**2))
    z+=.13*exp(-.5*(((x-.52)/.111)**2+((y-.78)/.094)**2))
    z+=.10*exp(-.5*(((x-.75)/.136)**2+((y-.23)/.124)**2))
    z+=.027*sin(11*x-3*y)**2*sin(7.5*y+1.5*x)**2+.013*cos(15*y+6*x)*sin(14*x+11*y)
    return z

def compute():
    z=elevation(XQ,YQ)
    rows=[]
    for key,xc,angle,f in CAMERAS:
        tilt=tan(angle*pi/180)
        def ray(x):return z+abs(x-XQ)*tilt
        prev=xc;hit=XQ
        assert ray(prev)>elevation(prev,YQ)
        for j in range(1,4096):
            x=xc+(XQ-xc)*j/4096
            if elevation(x,YQ)>=ray(x):
                lo,hi=prev,x
                for _ in range(45):
                    m=(lo+hi)/2
                    if elevation(m,YQ)>=ray(m):hi=m
                    else:lo=m
                hit=hi;break
            prev=x
        assert abs(ray(hit)-elevation(hit,YQ))<1e-9
        rows.append(dict(id=key,x=xc,z=ray(xc),angle=angle,feature=f,hit=hit,depth=ray(hit),visible=int(hit==XQ)))
    values=[v['feature'] for v in rows if v['visible']]
    assert [r['visible'] for r in rows]==[0,1,1]
    return dict(q=[XQ,YQ,z],views=rows,mean=sum(values)/len(values),
                naive=sum(v['feature'] for v in rows)/len(rows))

def rgb(hex_):return tuple(int(hex_[j:j+2],16) for j in (1,3,5))
def blend(lo,hi,u):
    return '#'+''.join('%02X'%round(a+(b-a)*min(1,max(0,u))) for a,b in zip(rgb(lo),rgb(hi)))

def surface(art,obs,n=55):
    # Screen projection of the orthographic height field. Painter order follows
    # the ground-plane view direction, from low x / high y to high x / low y.
    def proj(x,y,z):return (7+106*x+64*y,87+35.2*x-58.3*y-108*z)
    def ground(x,y):return proj(x,y,elevation(x,y))
    for side in range(2):
        xy=[(j/n,0) if not side else (1,j/n) for j in range(n+1)]
        art.poly('edge'+str(side),[ground(*p) for p in xy]+[proj(*xy[-1],-.045),proj(*xy[0],-.045)],
                 ['#59859B','#8AAEBE'][side],seal=True,lw=.32)
    cells=sorted(((i-j,i,j) for i in range(n) for j in range(n)))
    for _,i,j in cells:
        x,y=(i+.5)/n,(j+.5)/n
        e=.001
        slope=[(elevation(x+e,y)-elevation(x-e,y))/(2*e),
               (elevation(x,y+e)-elevation(x,y-e))/(2*e)]
        a,b=slope;lit=max(0,(.48*a-.35*b+.8)/math.sqrt(1+a*a+b*b))
        high=elevation(x,y)
        hue=blend('#5D98AF','#DCE8E4',.19+high*2.7)
        hue=blend(hue,'#F0ECE1',(high-.195)/.092)
        shade=blend('#234961',hue,lit*.97+.12)
        ps=[ground((i+u)/n,(j+v)/n) for u,v in [(0,0),(1,0),(1,1),(0,1)]]
        art.poly('tile%d_%d'%(i,j),ps,shade,seal=True,lw=.34)
    for level in (.055,.094,.133,.172,.211,.25):
        for _,i,j in cells:
            pts=[]
            corners=[((i+u)/n,(j+v)/n) for u,v in [(0,0),(1,0),(1,1),(0,1)]]
            for p,q in zip(corners,corners[1:]+corners[:1]):
                a,b=elevation(*p),elevation(*q)
                if (a<level)!=(b<level):
                    r=(level-a)/(b-a)
                    pts.append(proj(p[0]+(q[0]-p[0])*r,p[1]+(q[1]-p[1])*r,level))
            if len(pts)==2:art.line('h%d_%d_%d'%(int(level*1000),i,j),pts,'#7B9CA5',.28)
    line=[ground(i/160,YQ) for i in range(161)]
    art.line('halo',line,'white',2.5)
    art.line('transect',line,'ink',.92)
    art.dot('q',*ground(XQ,YQ),8,'berry',stroke='white',lw=1.3)
    art.dot('r',*ground(obs['views'][0]['hit'],YQ),6,'coral',stroke='white',lw=1.1)
    return [ground(XQ,YQ),ground(obs['views'][0]['hit'],YQ)]
def profile(art,obs):
    # Use equal units along the horizontal axis and the height axis.
    pt=lambda x,z:(11+x*164,121-z*164)
    ground=[pt(i/280,elevation(i/280,YQ)) for i in range(281)]
    art.poly('base',ground+[(175,126),(11,126)],'pale')
    for j in range(25):
        x=.02+j*.04
        art.line('slice'+str(j),[pt(x,elevation(x,YQ)),pt(x,-.03)],'#CDDDE5',.37)
    art.line('level',ground,'cool',1.12)
    q=pt(XQ,obs['q'][2])
    art.line('baseline',[(11,126),(175,126)],'line',.45)
    for row in obs['views']:
        k=row['id'];a=row['angle']*pi/180
        col='sea' if row['visible'] else 'coral'
        origin=pt(row['x'],row['z'])
        hit=pt(row['hit'],row['depth'])
        if not row['visible']:art.line('hidden',[hit,q],'rust',1,dash=True)
        art.line(k+'Ray',[origin,hit],col,1.3)
        # Draw cameras with their lens axis pointing exactly at q.
        sx=1 if row['x']<XQ else -1
        dx,dy=sx*cos(a),sin(a)
        def camera(u,v):return (origin[0]+u*dx-v*dy,origin[1]+u*dy+v*dx)
        art.poly(k+'Body',[camera(*xy) for xy in [(-6,-5),(4,-5),(4,5),(-6,5)]],'ink')
        art.poly(k+'Lens',[camera(*xy) for xy in [(3,-2),(8,-5),(8,5),(3,2)]],col)
        art.dot(k+'Lamp',*camera(-2,0),2.6,'white')
    art.dot('q',*q,8,'berry',stroke='white',lw=1.25)
    a=obs['views'][0]
    art.dot('r',*pt(a['hit'],a['depth']),6,'coral',stroke='white',lw=1.1)

def build(obs):
    nodes=[];lookup={};blocks={};coords={}
    def add(d):
        k=d['id'];assert k not in lookup
        nodes.append(d);lookup[k]=d;return d
    def block(k,l,t,w,h):
        blocks[k]=[k];coords[k]=(w,h)
        add(dict(id=k,kind='rect',frameGroup=True,x=l+w/2,y=t+h/2,w=w,h=h,fill=""))
    def put(k,d):
        w,h=coords[k];d.update(parent=k,x=d['x']-w/2,y=d['y']-h/2)
        return add(d)
    def lab(k,i,x,y,txt,z=9.3,c='ink',bold=False,align='middle',f='f0'):
        return put(k,dict(id=i,kind='label',x=x,y=y,text=txt,color=c,font=f,size=z,bold=bold,align=align))
    def title(k,i,x,txt):
        lab(k,i,x,7,txt,11.15,'ink',True,'start','f1')
    def dot(k,i,x,y,d,col):
        put(k,dict(id=i,x=x,y=y,kind='dot',w=d,h=d,fill=col))
    def box(k,i,x,y,w,h,col):
        put(k,dict(id=i,x=x,y=y,kind='rect',w=w,h=h,fill=col))
    def link(i,a,b,col,lw=.9):
        add(dict(id=i,kind='link',a=a,b=b,stroke=col,lw=lw,arrow=3.3,gap=1.3))
    block('site',4,6,183,168)
    title('site','fieldTitle',6,'Surface and transect')
    tile=Art('relief',91.5,83,183,137,alias='Synthetic terrain')
    (qx,qy),(rx,ry)=surface(tile,obs)
    put('site',tile.node)
    lab('site','onQ',qx+1,14.5+qy+10,'*q*',11.7,'berry',True)
    lab('site','onR',rx-5,14.5+ry-12,'*r*',11.7,'rust',True)
    lab('site','sliceInfo',91.5,158,'Synthetic terrain     *y* = 0.50',9.4,'gray')
    block('sight',193,6,186,168)
    title('sight','rayTitle',6,'First surface hit')
    rays=Art('profile',93,81,186,136,alias='Camera rays and cross section')
    profile(rays,obs)
    put('sight',rays.node)
    for key,x,y in [('A',23,71),('B',61,34.5),('C',159,52)]:
        v=obs['views']['ABC'.index(key)]
        lab('sight','lens'+key,x,y,key+'   '+str(v['angle'])+'°',9.75,'spruce' if v['visible'] else 'rust',True)
    lab('sight','qLabel',108,114,'*q*',11.6,'berry',True)
    lab('sight','rLabel',31,106,'*r*',11.6,'rust',True)
    lab('sight','hiddenLegend',93,158,'A hits *r* first.    B and C see *q*.',9.35,'gray')
    block('samples',390,6,112,98)
    title('samples','tableTitle',2,'View selection')
    lab('samples','colEye',12,27,'View',8.55,'gray')
    lab('samples','colHit',40,27,'Hit',8.55,'gray')
    lab('samples','colF',68,27,'Value',8.55,'gray')
    lab('samples','colKeep',97,27,'Keep',8.55,'gray')
    vals=obs['views']
    for j,row in enumerate(vals):
        key=row['id'];y=44+j*22;ok=row['visible']
        color='spruce' if ok else 'rust';p='fog' if ok else 'sand'
        box('samples','paper'+key,56,y,109,18,p)
        lab('samples','view'+key,12,y,key,10.7,color,True)
        dot('samples','mark'+key,33,y,5,'berry' if ok else 'coral')
        lab('samples','which'+key,44,y,'*q*' if ok else '*r*',10.1,'berry' if ok else 'rust',True)
        lab('samples','f'+key,68,y,str(row['feature']),10.6,'ink',True)
        lab('samples','keep'+key,97,y,str(ok),10.8,color,True)
    block('mean',390,118,112,54)
    lab('mean','resultName',56,7,'Visible-view mean',9.3,'spruce',True,'middle','f1')
    kept=[str(row['feature']) for row in vals if row['visible']]
    expr='('+' + '.join(kept)+') / '+str(len(kept))+' = '+format(obs['mean'],'g')
    lab('mean','value',56,24,expr,13,'ink',True)
    lab('mean','naive',56,44,'All views     '+format(obs['naive'],'.2f'),9.25,'gray')
    link('filter','samples.s','mean.n','spruce')
    data=dict(width=510,height=178,name='Visibility',title='Visibility-aware fusion of synthetic observations',
        font='f0',colors=COLORS,sizes={'body':9.5},nodes=nodes,start='markC')
    # Layout alternatives reuse every exact object. Numeric labels remain at print size.
    def alt(above=False):
        changes={}
        def place(k,l,t,w,h):
            changes[k]=dict(x=l+w/2,y=t+h/2,w=w,h=h)
        def field(k,**kw):changes.setdefault(k,{}).update(kw)
        def loc(k,x,y):
            owner=lookup[k]['parent'];b=changes[owner]
            field(k,x=round(x-b['w']/2,3),y=round(y-b['h']/2,3))
        def scene(k,key,art,title,sub,w,s):
            h=213;place(k,key,79 if above else 6,w,h)
            loc(title,8,7);loc(sub,w/2,200)
            a=lookup[art];loc(art,w/2,101)
            field(art,w=a['w']*s,h=a['h']*s)
            for o in nodes:
                if o.get('parent')==k and o['id'] not in (art,title,sub):
                    loc(o['id'],w/2+(o['x']-a['x'])*s,101+(o['y']-a['y'])*s)
        scene('site',4,'relief','fieldTitle','sliceInfo',213 if above else 245,1.12 if above else 1.32)
        scene('sight',227 if above else 259,'profile','rayTitle','hiddenLegend',277 if above else 245,1.45 if above else 1.29)
        y=7 if above else 225
        left=175 if above else 5;span=327
        place('samples',left,y,span,62)
        loc('tableTitle',5,7)
        for c,tx in zip(['Eye','Hit','F','Keep'],[0,1,2,3]):
            loc('col'+c,38,22+tx*11)
        for j,key in enumerate('ABC'):
            x=106+82*j
            loc('paper'+key,x,38.5);field('paper'+key,w=75,h=46)
            loc('view'+key,x,22);loc('mark'+key,x-6,33);loc('which'+key,x+4,33)
            loc('f'+key,x,44);loc('keep'+key,x,55)
        place('mean',5 if above else 352,y,150,62)
        for key,yy in [('resultName',9),('value',31),('naive',53)]:loc(key,75,yy)
        field('filter',a='samples.w' if above else 'samples.e',b='mean.e' if above else 'mean.w')
        return dict(height=297 if above else 293,reroute=False,patch=changes,
          name='先看均值' if above else '放大地形',
          why='从 7 与 5.33 的差距反查哪台相机只看见了山脊。' if above else '把视线和地形并列，同一行读出三个相机的首次交点。')
    plans=dict(name='从地表到均值',why='沿剖面依次辨认地表、遮挡和保留值。',blocks=blocks,focus=['relief','profile','value'],
      choose=0,reason='紧凑横排保留实际光路。相机在右表一一对应，两个命中的相同位置用同一记号标出。',
      variants=[alt(),alt(True)],
      reading=[
       dict(name='同一个地表点',path=['relief--q','profile--q','markB','markC','filter','value'],
            sameMark=['relief--q','profile--q','markB','markC'],
            test=dict(ask='三个投影都落在地表。哪些数值可以计入 q 的均值？',answer='B 和 C 先遇到 q，保留 9 和 5。A 先遇到 r，剔除 2。',show=['profile--q','fB','fC','value'],compare=['profile--r','fA'])),
       dict(name='被山脊挡住的视线',path=['relief--r','profile--r','markA','keepA'],sameMark=['relief--r','profile--r','markA'],
            test=dict(ask='只把视角 A 的值加倍，筛选后的均值会变化吗？',answer='不会。A 在山脊处就遇到了表面，权重为 0。所有视角的直接均值会变。',show=['profile--r','keepA','value'],compare=['naive']))])
    return data,plans
def main(out):
    folder=Path(out).expanduser().absolute()
    folder.mkdir(exist_ok=False,parents=True)
    obs=compute();doc,plans=build(obs)
    (folder/'visibility.py').write_bytes(Path(__file__).read_bytes())
    def save(k,v):
        (folder/k).write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    save('scene.json',doc);save('plans.json',plans);save('observations.json',obs)
    method="""A synthetic terrain is cut at y = 0.50. Three cameras look at the same target q in this section. For each camera, find the first intersection with the height field. Discard the sample if the intersection occurs before q. Camera A hits a ridge at r. Cameras B and C see the target. We assign synthetic scalar features 2, 9 and 5 to the three samples. Compute the arithmetic mean only over visible samples. The unfiltered arithmetic mean is a comparison, not an input to the visibility test."""
    (folder/'method.txt').write_text(method+'\n',encoding='utf-8')
    def check(name,ids,ev,find):
        checks=[v['text'] for v in doc['nodes'] if v['id'] in ids.split() and v['kind']=='label']
        return dict(name=name,ids=ids.split(),evidence=ev,require=checks,code=[dict(file='visibility.py',find=find,status='aligned')])
    save('bindings.json',[
        check('剖面位置','relief sliceInfo','cut at y = 0.50','XQ,YQ=' + '.595,.5'),
        check('首次交点','profile rLabel','first intersection with the height field','if elevation(x,YQ)' + '>=ray(x):'),
        check('遮挡门控','keepA keepB keepC','Discard the sample if the intersection occurs before q','visible=int(' + 'hit==XQ)'),
        check('目标读出','value','arithmetic mean only over visible samples','mean=sum(values)' + '/len(values)')])
    save('talk.json',[
      dict(title='沿地表取剖面',note='从同一块合成地形取出点 q 所在的剖面。',ids=['site']),
      dict(title='首个交点',note='从 A 到 q 的途中先遇到了山脊 r。',ids=['sight']),
      dict(title='排除遮挡',note='仅保留可以看到目标的两路样本。',ids=['samples']),
      dict(title='只平均可见值',note='两路的均值为 7。计入被遮挡的样本会把它降到约 5.33。',ids=['filter','mean'])])
    (folder/'caption.txt').write_text('Visibility-aware aggregation on a synthetic surface. Rays originate at the three camera centers. A reaches the ridge at r before it could reach q. Only B and C contribute to the mean at q. The terrain and features are constructed for illustration.\n',encoding='utf8')
    subprocess.run([sys.executable,SK/'studio/build.py',folder/'scene.json','--plans',folder/'plans.json',
        '--paper',folder/'method.txt','--bindings',folder/'bindings.json','--code-root',Path(__file__).resolve().parent,
        '--code-excerpts','--talk',folder/'talk.json','--proof','--strict-layout','--out',folder/'Figure.html'],check=True)

if __name__=='__main__':main(sys.argv[1])
