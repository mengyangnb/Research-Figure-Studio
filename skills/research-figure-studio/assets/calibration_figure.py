#!/usr/bin/env python3
"""An editable method figure backed by a synthetic height field, not an experiment."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image
import matplotlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from paper_scene import Scene

INK, PETROL, SHADE = "#283540","#126762","#E2F0ED"
HEIGHT = ("viridis", -1.2, 1.8)
DELTA = ("RdBu_r", -1., 1.)


def simulate(bias):
    # A fixed left-hand strip is unchanged by construction. Values in mm.
    v,u = np.mgrid[0:480,0:640]/np.array([479.,639.])[:,None,None]
    def bump(cx,cy,sx,sy):
        return np.exp(-.5*(((u-cx)/sx)**2+((v-cy)/sy)**2))
    a = (.73*np.sin(5*u+1.6*v)*np.cos(3.1*v)-.2*np.cos(12*v-3*u)
         +.75*bump(.74,.32,.16,.18)+.19*np.sin(12*u+4*v))
    stable = u<.125
    # A raised rim and a recessed oblique groove with rounded ends.
    radius = np.hypot(u-.46,.75*(v-.35))
    rim = .449*np.exp(-.5*((radius-.093)/.019)**2)
    along = np.clip(.8*(u-.705)-.45*(v-.66),-.154,.154)
    dist = np.hypot(u-.705-.8*along,.75*(v-.66)+.6*along)
    groove = (.75-.38*along)*np.exp(-.5*(dist/.018)**2)
    change = rim-groove
    change[stable] = 0.
    noise = .015*np.sin(25*v+18*u)+.008*np.cos(40*u-27*v)
    noise += np.random.default_rng(41).uniform(-.009,.009,a.shape)
    noise -= np.median(noise[stable])
    b = a+bias+change+noise
    d = b-a
    offset = float(np.median(d[stable]))
    corrected = d-offset
    if not np.isclose(offset,bias) or not np.allclose(corrected,change+noise):
        raise ValueError("Synthetic calibration failed")
    return a,b,d,stable,offset,corrected


def image(data, scale, out):
    name,lo,hi=scale
    if np.min(data)<lo or np.max(data)>hi:
        raise ValueError("Scale clips a field; choose new limits for the pair")
    table = matplotlib.colormaps[name]
    Image.fromarray(table((data-lo)/(hi-lo),bytes=True)[...,:3]).save(out)
    return out


def draw(args):
    a,b,d,mask,offset,residual = simulate(args.bias)
    p = Scene(510,195,"Synthetic surface measurements with a shared vertical offset",
              args.regular,args.bold)
    def title(x,key,title):
        p.label(x,11,key,12,True,anchor="start")
        p.label(x+13,11,title,10.6,True,anchor="start")
    def arrow(pts, color=INK, dashed=False):
        p.path(pts,color,.96,dashed,arrow=4.6)
    def bar(x,y,w,scale,title,out):
        z = np.broadcast_to(np.linspace(*scale[1:],round(w*5)),(24,round(w*5)))
        p.picture(x,y,w,4.8,image(z,scale,out))
        for f,v in [(0,scale[1]),(1,scale[2])]:
            p.label(x+w*f,y+11,f"{v:g}".replace("-","−"),7.4)
        if scale[1]==-scale[2]:
            p.label(x+w/2,y+11,"0",7.4)
        p.label(x+w/2,y-8,title,8.2,True)
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        with p.group("paired-measurements"):
            title(6,"a","Paired scans")
            for j,(label,vals,top) in enumerate([("Baseline  A",a,24),("Repeat  B",b,94)]):
                p.picture(9,top,68,51,image(vals,HEIGHT,temp/f"scan{j}.png"))
                p.label(43,top+58,label,8.6)
            p.path([(80,49.5),(99,49.5),(99,119.5),(80,119.5)],INK,.9,guard=True)
            p.dot(99,84.5,1.65,INK)
            arrow([(99,84.5),(119,84.5)])
        with p.group("raw-difference"):
            title(122,"b","Estimate the shared offset")
            p.picture(122,42.5,112,84,image(d,DELTA,temp/"raw.png"))
            p.path([(123.2,44),(135.9,44),(135.9,125),(123.2,125),(123.2,44)],INK,.78,dash=True)
            p.label(122,29,"Stable strip  Ω",8.4,anchor="start")
            p.path([(129.5,35),(129.5,42.5)],INK,.65,guard=True)
            p.label(178,137,"Measured change  Δ = B − A",9)
        with p.group("offset-estimator"):
            p.rect(254,27,92,75,SHADE)
            p.label(300,37,"Median over Ω",9.1,True)
            counts,edges=np.histogram(d[mask],bins=21,range=(offset-.03,offset+.03))
            for j,c in enumerate(counts):
                if c:
                    height=22*c/counts.max()
                    p.rect(263.25+j*3.5,70-height,2.85,height,"#6BACA6")
            p.path([(263,70),(337,70)],INK,.52)
            p.path([(300,44),(300,73)],PETROL,1.1)
            p.label(300,85,f"b = {offset:+.2f} mm",10,True)
            arrow([(237,64),(251,64)],PETROL,True)
        with p.group("subtract-offset"):
            arrow([(237,114),(290,114)])
            p.dot(300,114,7.7,"#FFFFFF",INK,.95)
            p.path([(296.2,114),(303.8,114)],INK,1.1)
            arrow([(300,92),(300,105.8)],PETROL,True)
            arrow([(308,114),(359,114),(359,84.5),(382,84.5)])
            p.label(300,137,"Subtract b at every position",8.6)
        with p.group("corrected-field"):
            title(385,"c","Local change")
            p.picture(385,42.5,112,84,image(residual,DELTA,temp/"corrected.png"))
            p.label(441,137,"Corrected change  C = Δ − b",9)
        with p.group("units-and-provenance"):
            bar(10,174,67,HEIGHT,"Height  (mm)",temp/"height.png")
            bar(183,174,188,DELTA,"Measured and corrected change  (mm)",temp/"delta.png")
            p.label(497,179,"Synthetic example",8.2,anchor="end")
        paths = p.save(args.out,pptx=args.pptx)
    print(f"Synthetic median offset {offset:+.4f} mm, {mask.sum()} reference pixels; no clipping.")
    for path in paths:
        print(path)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--bias",type=float,default=.40,choices=(.2,.3,.4,.5))
    cli.add_argument("--pptx",action="store_true")
    cli.add_argument("--regular",type=Path)
    cli.add_argument("--bold",type=Path)
    draw(cli.parse_args())
