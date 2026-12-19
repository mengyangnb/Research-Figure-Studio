#!/usr/bin/env python3
"""Two original, constructed teaching examples. No learned results or external files."""
from collections import defaultdict
from math import sin, cos, exp, pi
from pathlib import Path
import argparse
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"studio"))
from illustrate import Art, cloud, component

W=175*72/25.4
ink="#161E23"
navy="#215376"
warm="#BC4521"
cool="#157973"
gray="#85969F"

def text(k,x,y,s,size=9.4,**kw):
    return dict(id=k,kind="label",x=x,y=y,text=s,size=size,**kw)

def arrow(k,x,y,u,v,stroke=ink,lw=.8,tip=3.8,**kw):
    return dict(id=k,kind="path",points=[[x,y],[u,v]],stroke=stroke,lw=lw,arrow=tip,**kw)

def scene(name,nodes,h,start):
    return dict(name=name,title="Constructed geometry for teaching",width=W,height=h,
                start=start,colors={},sizes=dict(body=9.4),nodes=nodes)

def binning():
    # A single set of points drives every view and every occupied cell.
    xyz=component(n=128)
    cell=lambda x:int(min(10,max(0,(x+1.01)/2.02*11)))
    bins=defaultdict(list)
    for i,(x,y,z) in enumerate(xyz):
        bins[cell(y),cell(x)].append(i)
    focus=(6,8)
    selected=bins[focus]
    assert len(selected)>5
    nodes=[]
    add=nodes.append
    add(cloud("scan",61,63,116,100,xyz,az=28,el=32,accent=selected,
              diameter=1.60,fill=navy,highlight=warm))
    add(arrow("project",124,63,147,63))
    add(text("xy",135,51,"*xy*",10))
    g=Art("view",198,63,90,90,navy,warm)
    unit=90/11
    x0=focus[1]*unit
    y0=focus[0]*unit
    g.rect("box",x0+unit/2,y0+unit/2,unit,unit,"#FBE5D5")
    for j in range(12):
        s=unit*j
        g.line("col%d"%j,[(s,0),(s,90)],"#BACAD3",.36)
        g.line("row%d"%j,[(0,s),(90,s)],"#BACAD3",.36)
    for i,(x,y,_) in enumerate(xyz):
        g.dot("p%d"%i,45+45*x/1.01,45+45*y/1.01,1.37,"@accent" if i in selected else "@fill")
    g.rect("outline",x0+unit/2,y0+unit/2,unit,unit,"",stroke=warm,lw=1.1)
    for i,k in enumerate([0,1]):
        add(arrow("guide%d"%i,153+x0+unit,18+y0+unit*k,275,24+71*k,"#BBA397",.54,0))
    add(g.node)
    # Enlarged vertical slice through the highlighted cell.
    s=Art("slice",311,59.5,72,71,navy,warm)
    s.rect("paper",36,35.5,72,71,"#FCF5F0")
    zmax=max(xyz[i][2] for i in selected)
    zmin=min(xyz[i][2] for i in selected)
    for j,z in enumerate(sorted(set(xyz[i][2] for i in selected))):
        same=[i for i in selected if xyz[i][2]==z]
        y=58-45*(z-zmin)/(zmax-zmin)
        active=z==zmax
        s.line("level%d"%j,[(6,y),(66,y)],warm if active else "#D2D4D2",.7 if active else .32)
        for b,i in enumerate(same):
            u=12+48*(b+.5)/len(same)
            s.dot("p%d"%i,u,y,3.9 if active else 3,"@accent" if active else "@fill",stroke="#FFFFFF",lw=.45)
    add(s.node)
    add(arrow("z",278,91,278,29,ink,.65,3.3))
    add(text("zLabel",278,18,"*z*",10))
    add(text("pool",311,14,"max *z*",10.4,bold=True))
    add(text("count",311,103,str(len(selected))+" samples",9.1))
    add(arrow("reduce",352,63,384,63))
    add(text("forall",368,45,"all\ncells",8.6))
    out=Art("map",439,63,90,90,navy,warm)
    for (i,j),points in bins.items():
        z=max(xyz[k][2] for k in points)
        out.rect("r%dc%d"%(i+1,j+1),unit*(j+.5),unit*(i+.5),unit-.42,unit-.42,
                 tone=round(1.65*(.52-z),5))
    out.rect("outline",x0+unit/2,y0+unit/2,unit+.35,unit+.35,"",stroke=warm,lw=1.35)
    add(out.node)
    for k,x,s in [("point",61,"3D points"),("flat",198,"Projected cells"),("elev",311,"One cell"),("heights",439,"Height map")]:
        add(text("tag_"+k,x,121,s,10.4,bold=True))
    return scene("Height projection",nodes,131,"view")


def alignment():
    # A continuous illustrative signal sampled in two clocks. Store one latent
    # curve, one monotonic time warp and the exact inverse. No measured data.
    pivots=[.17,.44,.68,.84]
    offsets=[.22,.53,.62,.90]
    def warp(t,xs,ys):
        X=[0]+xs+[1]
        Y=[0]+ys+[1]
        for i in range(len(X)-1):
            if X[i]<=t<=X[i+1]:
                return Y[i]+(t-X[i])*(Y[i+1]-Y[i])/(X[i+1]-X[i])
        raise ValueError("outside [0,1]")
    def signal(t):
        return sum(a*exp(-((t-p)/s)**2)*(.76*cos(f*(t-p))+.24) for p,a,s,f in
                   zip(pivots,[.66,1,.83,.48],[.043,.067,.031,.042],[81,137,122,158]))
    def shape(key,xc,yc,xs,palette):
        g=Art(key,xc,yc,141,38,palette)
        g.line("base",[(0,21),(141,21)],"#CDD4D4",.44)
        pts=[]
        for i in range(421):
            t=i/420
            pts.append((t*141,21-18*signal(warp(t,xs,pivots))))
        g.line("trace",pts,"@fill",1.11)
        for i,p in enumerate(xs):
            g.dot("peak%d"%i,141*p,21-18*signal(pivots[i]),4.4,"@fill",stroke="#FFFFFF",lw=.65)
        return g.node
    nodes=[]
    add=nodes.append
    for k,x,s in [("raw",88,"Unaligned traces"),("map",244,"Time correspondence"),("reg",411,"After resampling")]:
        add(text("stage_"+k,x,126,s,10.35,bold=True))
    for k,x,second in [("raw",88,offsets),("fixed",411,pivots)]:
        band=Art(k+"_links",x,62,141,109)
        for j,(a,b) in enumerate(zip(pivots,second)):
            u=141*a
            v=141*b
            band.poly("area%d"%j,[(u-3.5,10),(u+3.5,10),(v+3.5,97),(v-3.5,97)],"#F0E6D7" if k=="raw" else "#DDEDE6")
            band.line("tracer%d"%j,[(u,20),(v,77)],"#9C846C" if k=="raw" else "#6D9C8B",.54,dash=True)
        add(band.node)
        add(shape(k+"_one",x,33,pivots,navy))
        add(shape(k+"_two",x,92,second,warm))
    for i,(y,s,col) in enumerate([(35,"*A*",navy),(94,"*B*",warm)]):
        add(text("trace%d"%i,8,y,s,10.4,color=col,bold=True))
    add(arrow("fit",158,64,187,64))
    g=Art("timewarp",244,63,88,88,cool)
    g.line("axes",[(0,0),(0,88),(88,88)],ink,.73)
    g.line("same",[(0,88),(88,0)],gray,.64,dash=True)
    coords=[(a*88,88-b*88) for a,b in zip(pivots,offsets)]
    for j,(u,v) in enumerate(coords):
        g.line("h%d"%j,[(0,v),(u,v)],"#DAA78E",.55)
        g.line("v%d"%j,[(u,v),(u,88)],"#87A9BE",.55)
    g.line("map",[(0,88)]+coords+[(88,0)],"@fill",1.55)
    for j,(u,v) in enumerate(coords):
        g.dot("a%d"%j,u,88,4.35,navy)
        g.dot("b%d"%j,0,v,4.35,warm)
        g.dot("pair%d"%j,u,v,5.4,"@fill",stroke="#FFFFFF",lw=.7)
    add(g.node)
    add(text("xA",294,106,"*t*_{A}",9.1,color=navy))
    add(text("yB",198,10,"*t*_{B}",9.1,color=warm))
    add(text("map",311,48,"*B*(*f*(*t*))",9.8))
    add(arrow("warp",296,64,336,64))
    return scene("Time alignment",nodes,136,"timewarp")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    for k,make in [("projection",binning),("warp",alignment)]:
        (args.output/(k+".json")).write_text(json.dumps(make(),ensure_ascii=False,indent=1),encoding="utf8")
