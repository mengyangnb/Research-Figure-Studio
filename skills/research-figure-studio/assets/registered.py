#!/usr/bin/env python3
"""Constructed worked example. No external assets, measured scores or training data.

All views reference the same 12 periodic profiles. This is a teaching problem,
not an engineering model of involute gearing. Call with the desired JSON path.
"""
from pathlib import Path
import sys,json,math
from statistics import median
from math import pi,sin,cos,exp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"studio"))
from illustrate import Art,surface
from illustrations import arrow,text,scene

ink="#192B39"
navy="#286081"
gray="#748897"
warm="#BC471D"
pale="#E8F0F3"
N=12
steps=24
target=11


def height(j,i,amplitude=.145):
    # Radius at a fixed phase; one local depression on the last tooth.
    t=abs(i/steps-.5)
    q=min(1,max(0,(.36-t)/.17))
    error=(.008*sin(j*2.3+.15*i)-.006*cos(.58*i+j))*sin(pi*i/steps)
    dent=amplitude*exp(-.5*((i-13)/1.95)**2) if j==target else 0
    return .80+.2*q+error-dent


def records(amplitude=.145):
    if not .095<=amplitude<=.175:
        raise ValueError("Use a radial depression from 0.095 through 0.175 for this fixed axis layout")
    rows=[[height(j,i,amplitude) for i in range(steps+1)] for j in range(N)]
    ref=list(map(median,zip(*rows)))
    errors=[[abs(a-b) for a,b in zip(row,ref)]for row in rows]
    return rows,ref,errors


def mesh(rows):
    # Cross-section of a hollow, stepped circular part. Use separate faces
    # for each segment, preserving the tooth ID in the palette.
    xyz,faces,palette=[],[],{}
    rings=9
    tones=["#A8BDC6","#81A3B4","#547E93","#AEC6CF",
           "#416879","#698CA0","#395F76","#7096AB"]
    for j,row in enumerate(rows):
        for i,r in enumerate(row[:-1]):
            t=(j+i/steps)*2*pi/N
            for radius,z in ((r,0),(r,.18),(r-.018,.20),(.71,.2),(.69,.182),
                             (.51,.182),(.47,.30),(.29,.30),(.29,0)):
                xyz.append((radius*cos(t),radius*sin(t),z))
            base=(j*steps+i)*rings
            nxt=(base+rings)%(N*steps*rings)
            for a in range(rings-1):
                color=tones[a]
                if j==target and a<=2:color="#D1612B"
                palette[len(faces)]=color
                faces.append((base+a,nxt+a,nxt+a+1,base+a+1))
    return xyz,faces,palette


def registered(amplitude=.145):
    rows,ref,errors=records(amplitude)
    nodes=[]
    add=nodes.append
    for k,x,t in [('surface',68,'Repeated geometry'),('align',235,'Align by tooth phase'),('error',416,'Residual by phase')]:
        add(text(k+'Title',x,9,t,size=11,bold=True))
    xyz,faces,palette=mesh(rows)
    add(surface('wheel',68,75,131,109,xyz,faces,az=-22,el=49,
                palette=palette,shade=True,light=(-.5,-.37,.88)))
    add(text('nom',64,140,'12 teeth',size=9,bold=True))
    add(text('material',64,152,'Constructed surface',size=8.5))
    add(arrow('register',139,75,159,75))
    add(text('phase',149,63,'*φ*',size=11))
    # All profiles have identical value limits; thin lines are the other teeth.
    a=Art("profiles",234,78,126,90)
    def point(i,z):return 5+119*i/steps,77-267*(z-.78)
    a.line("axis",[(5,2),(5,81),(125,81)],ink,.64)
    for i in (0,6,12,18,24):
        x=point(i,.78)[0]
        a.line("tick%d"%i,[(x,81),(x,84)],ink,.55)
    for j,r in enumerate(rows):
        if j!=target:a.line("t%d"%(j+1),[point(i,v) for i,v in enumerate(r)],"#A1B6C0",.54)
    p=[point(i,r) for i,r in enumerate(ref)]
    q=[point(i,r) for i,r in enumerate(rows[target])]
    a.poly("gap",p[7:21]+list(reversed(q[7:21])),"#FFE5D3")
    a.line("sample",q,warm,1.55)
    a.line("reference",p,navy,1.25,dash=True)
    i=errors[target].index(max(errors[target]))
    a.line("gapMark",[p[i],q[i]],warm,.9)
    a.dot("low",*q[i],4,warm)
    a.dot("high",*p[i],4,navy)
    add(a.node)
    add(text("r",177,24.5,"Radius",size=8.75))
    add(text("peak",234,34.5,"Median",size=9,color=navy,bold=True))
    add(text("dent",234,33+q[i][1]+11,"Tooth 12",size=9,color=warm,bold=True))
    add(text("gapSize",249,33+.5*(p[i][1]+q[i][1]),"*e*",size=11,bold=True,color=warm))
    add(text("axis0",176,125,"0",size=8))
    add(text("axis1",295,125,"1",size=8))
    add(text("axisX",235,126,"Phase *φ*",size=9))
    add(text("errEq",235,148,"*e* = | radius − median |",size=9.6))
    add(arrow("residual",306,75,332,75))
    add(text('resSymbol',319,63,'*e*',size=11))
    m=Art("residuals",416,76,148,93)
    # Mark widths are display units. Height is the original tooth ID.
    maximum=max(map(max,errors))
    for j,row in enumerate(errors):
        for i,v in enumerate(row):
            color=warm if j==target else navy
            m.rect("t%d_p%d"%(j+1,i),9+i*4.23,4+j*7.68,4.25,6.85,
                   color,tone=.97*(1-(v/maximum)**.60),seal=True,lw=.12)
        bar=max(row)/maximum*28
        m.rect("max%d"%(j+1),118+bar/2,4+j*7.68,bar,4.8,warm if j==target else navy)
    m.line("sep",[(118,.2),(118,92.5)],gray,.57)
    add(m.node)
    add(text("id",350,22,"Tooth",size=8.4))
    add(text("phi",402,22,"Phase *φ*",size=8.45))
    add(text("max",473,22,"Max. *e*",size=8.45))
    for j in (0,5,11):
        add(text("row%d"%j,341,33.5+j*7.68,str(j+1),size=8.35,
                 color=warm if j==target else ink,align="end",bold=j==target))
    add(text("j",409,140,"Largest deviation at tooth 12",size=9.55,bold=True))
    add(text("sub",409,152,"Same scale for all teeth",size=8.45))
    s=scene("Registered profiles",nodes,161,"wheel")
    s["overview"]=dict(headings=["surfaceTitle","alignTitle","errorTitle"],outputs=["j"],
                       caption="Constructed teaching example. Twelve radial profiles are aligned by normalized phase. The largest absolute deviation from the pointwise median is at the damaged tooth. Each row at right shows one profile with its maximum at the margin. Colour denotes tooth identity and darkness follows the same power transformation of residual magnitude across rows.")
    return s

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--amplitude",type=float,default=.145)
    args=parser.parse_args()
    demo=registered(args.amplitude)
    args.output.parent.mkdir(exist_ok=True,parents=True)
    args.output.write_text(json.dumps(demo,indent=1,ensure_ascii=False),encoding="utf8")
