#!/usr/bin/env python3
"""Editable print-size example. All traces are synthetic. Positive lag means x is late."""
import argparse
from math import exp, sin, sqrt
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from paper_scene import Scene, family

BLUE, ORANGE, TEAL = "#275784", "#C95221", "#107D78"
AXIS, GUIDE, PALE = "#526171", "#AAB9C3", "#DDEFEA"


def signals(delay):
    def pulse(t,c,s):
        return exp(-.5*((t-c)/s)**2)
    r = [.93*pulse(t,16,3)+.41*pulse(t,26,2)+.72*pulse(t,49,5)
         +.86*pulse(t,73,2.5)+.31*pulse(t,81,2) for t in range(101)]
    x = [(.94*r[t-delay] if t>=delay else 0)+.025*(1+sin(.57*t)) for t in range(101)]
    # C(l) = sum_t r[t] x[t+l] / (||r|| ||x||); zero extension, fixed norms.
    norm = sqrt(sum(y*y for y in r)*sum(y*y for y in x))
    c = {j:sum(y*x[t+j] for t,y in enumerate(r) if 0<=t+j<len(x))/norm
         for j in range(-18,19)}
    peak = max(c,key=c.get)
    if peak != delay:
        raise ValueError("Check imposed and recovered delays")
    return r,x,c,peak


def draw(a):
    r,x,c,lag = signals(a.shift)
    p = Scene(510,228,"Time lag from a pair of synthetic signals",a.regular,a.bold)

    def title(x,y,letter,word):
        p.label(x,y,letter,12,True,anchor="start")
        p.label(x+13,y,word,10.7,True,anchor="start")

    def axis(x0,x1,y,ticks,label):
        p.path([(x0,y),(x1,y)],AXIS,.65)
        for v,x in ticks:
            p.path([(x,y),(x,y+2.7)],AXIS,.6)
            p.label(x,y+8,str(v).replace("-","−"),7.4)
        p.label((x0+x1)/2,y+20,label,8.7)

    def trace(xx,values,base,amp,col,dash=False):
        p.path([(xx(i),base-amp*v) for i,v in enumerate(values)],col,1.32,dash=dash)

    def key(x,y,color,label,broken=False):
        p.path([(x,y),(x+16,y)],color,1.45,dash=broken)
        p.label(x+21,y,label,8.4,anchor="start")

    left = lambda t: 14+2.31*t
    with p.group("observed-traces"):
        title(7,12,"a","Observed signals")
        p.label(245,12,"Synthetic example",8.0,anchor="end")
        p.rect(left(16),37,left(16+lag)-left(16),86,"#F9ECDD")
        p.label(left(16+lag/2),28,f"+{lag} samples",8.3,True)
        for u in (16,16+lag):
            p.path([(left(u),37),(left(u),123)],"#B38965",.48,dash=True,guard=True)
        key(95,29,BLUE,"Reference  r(t)")
        key(95,79,ORANGE,"Delayed  x(t)")
        p.path([(14,71),(245,71)],GUIDE,.5)
        trace(left,r,70,33,BLUE)
        trace(left,x,122,33,ORANGE)
        for u,values,base,color in [(16,r,70,BLUE),(16+lag,x,122,ORANGE)]:
            p.dot(left(u),base-33*values[u],2.2,color,"#FFFFFF",.6)
        axis(14,245,123,[(v,left(v)) for v in range(0,101,20)],"Sample index  t")
    score_x = lambda j: 288+(j+18)*5.7
    score_y = lambda v: 123-84*v
    with p.group("lag-estimate"):
        title(265,12,"b","Normalized cross-correlation")
        for v in (0,.5,1):
            y = score_y(v)
            if v:
                p.path([(288,y),(score_x(18),y)],GUIDE,.48,dash=True,guard=True)
            p.label(282,y,"%g" % v,7.4,anchor="end")
        pts = [(score_x(j),score_y(val)) for j,val in c.items()]
        p.path([(288,123)]+pts+[(score_x(18),123)],None,fill=PALE)
        p.path(pts,TEAL,1.4)
        u,v = score_x(lag),score_y(c[lag])
        p.path([(u,v),(u,123)],TEAL,.85,dash=True)
        p.dot(u,v,2.55,TEAL,"#FFFFFF",.6)
        p.label(u,28,f"Peak at +{lag}",8.8,True)
        p.path([(288,37),(288,123)],AXIS,.65)
        axis(288,score_x(18),123,[(j,score_x(j)) for j in range(-18,19,6)],"Lag  (samples)")
    with p.group("alignment-rule"):
        title(7,166,"c","Aligned signals")
        key(12,184,BLUE,"Reference  r(t)")
        key(12,198,ORANGE,f"Shifted  x(t + {lag})",True)
        p.path([(109,188),(131,188)],AXIS,1.05,arrow=4.6)
    with p.group("aligned-traces"):
        n = len(r)-lag
        aligned = lambda t: 146+350*t/(n-1)
        trace(aligned,r[:n],199,46,BLUE)
        trace(aligned,x[lag:],199,46,ORANGE,True)
        ticks = list(range(0,n-8,20))+[n-1]
        axis(146,496,200,[(t,aligned(t)) for t in ticks],"Sample index on common support")
    paths = p.save(a.out,pptx=a.pptx)
    print(f"Synthetic signals. Imposed lag = {a.shift}, estimated = {lag}, peak = {c[lag]:.5f}.")
    print("Fonts:",", ".join(family(f) for f in p.fonts))
    for file in paths:
        print(file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True,help="New path stem without suffix")
    parser.add_argument("--shift",type=int,choices=range(3,14),default=6)
    parser.add_argument("--pptx",action="store_true")
    parser.add_argument("--regular",type=Path)
    parser.add_argument("--bold",type=Path)
    draw(parser.parse_args())
