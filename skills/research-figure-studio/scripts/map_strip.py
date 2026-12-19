#!/usr/bin/env python3
"""Plot co-registered 2-D NPZ arrays with a shared, explicit linear color scale and audit trail."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


def sha(file):
    h = hashlib.sha256()
    with file.open("rb") as fp:
        for block in iter(lambda: fp.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()


def load_data(a):
    import numpy as np
    lo,hi = a.scale
    if not (math.isfinite(lo) and math.isfinite(hi) and hi>lo and math.isfinite(hi-lo)):
        raise ValueError("Supply a finite, increasing --scale LOW HIGH")
    series = []
    details = []
    with np.load(a.source,allow_pickle=False) as data:
        for item in a.panel:
            title,sep,key = item.rpartition("=")
            if not sep or not title.strip() or not key or key not in data:
                raise ValueError("Need --panel 'Display label=array_key' from this NPZ: " + item)
            src = data[key]
            if src.ndim!=2 or not src.size or src.dtype.kind not in "iuf":
                raise ValueError("Select a single 2-D real numeric plane for " + key)
            if series and src.shape != series[0].shape:
                raise ValueError("Array shape mismatch; establish registration before plotting")
            series.append(src.astype("float64"))
            details.append({"title":title,"key":key,"dtype":str(src.dtype)})
        if a.mask:
            mask = data[a.mask]
            if mask.shape != series[0].shape or mask.dtype.kind not in "biuf" or not np.isin(mask,(0,1)).all():
                raise ValueError("Mask must be a 0/1 array on the same grid")
            mask = mask.astype(bool)
            if not mask.any():
                raise ValueError("Empty valid mask")
        else:
            mask = np.ones(series[0].shape,dtype=bool)
    for vals,meta in zip(series,details):
        valid = vals[mask]
        if not np.isfinite(valid).all():
            raise ValueError("Nonfinite value on valid support: " + meta["key"])
        clipped = int(((valid < lo)|(valid > hi)).sum())
        meta.update(min=float(valid.min()),max=float(valid.max()),clipped=clipped)
        if clipped and not a.allow_clip:
            raise ValueError(f"{meta['key']}: {clipped} values outside scale. Inspect limits before --allow-clip.")
    if a.verify_difference:
        if len(series)!=3 or not math.isfinite(a.atol) or a.atol<0:
            raise ValueError("Need three scalar maps and a nonnegative finite --atol")
        lhs,offset,rhs = (x[mask] for x in series)
        err = np.abs((lhs-offset)-rhs).max()
        if not math.isfinite(err) or err>a.atol:
            raise ValueError(f"First − second ≠ third on valid pixels; max |error| = {err:.8g}")
    info = dict(source=a.source.name,sha256=sha(a.source),sample=a.sample,
                shape=list(mask.shape),mask=a.mask,valid_pixels=int(mask.sum()),
                panels=details,cmap=a.cmap,scale=a.scale,scale_label=a.label,
                display="linear, upper-left origin, original grid, no smoothing; invalid cells gray",
                display_allow_clipping=a.allow_clip)
    if a.verify_difference:
        info["difference_check"] = dict(atol=a.atol, max_abs_error=float(err))
    return series,mask,info


def draw(a):
    import numpy as np
    from PIL import Image
    import matplotlib
    from paper_scene import Scene
    if not a.sample.strip() or not a.label.strip():
        raise ValueError("Identify the sample and the scalar quantity")
    if not math.isfinite(a.width_mm) or a.width_mm<=0:
        raise ValueError("Expected positive width")
    series,mask,info=load_data(a)
    info["matplotlib"] = matplotlib.__version__
    palette = matplotlib.colormaps[a.cmap]
    n = len(series)
    W = a.width_mm*72/25.4
    edge,gap = (4.,6.) if W<300 else (7.,9.)
    side = (W-2*edge-gap*(n-1))/n
    h = side*mask.shape[0]/mask.shape[1]
    if min(side,h)<18 or h>1200:
        raise ValueError("Choose a suitable panel count, aspect ratio or width")
    if not 36<=a.dpi<=1200:
        raise ValueError("Use 36..1200 dpi")
    top = 34 if a.heading else 19
    scene = Scene(W,h+top+43,"Shared scale: "+a.label+" | "+a.sample,a.regular,a.bold)
    if a.heading:
        with scene.group("annotation"):
            scene.label(W/2,9,a.heading,9.6,max_w=W-10)
    manifest = Path(str(a.out)+".json")
    if manifest.exists() or manifest.is_symlink():
        raise FileExistsError("Use a new output stem")
    lo,hi=a.scale
    info.update(width_mm=a.width_mm,heading=a.heading,png_dpi=a.dpi)
    info["source_ppi"]=round(72*mask.shape[1]/side,2)
    with TemporaryDirectory() as td:
        for i,(z,meta) in enumerate(zip(series,info["panels"])):
            x = edge+i*(side+gap)
            v = np.zeros(mask.shape,dtype=float)
            v[mask] = np.clip((z[mask]-lo)/(hi-lo),0,1)
            rgb=palette(v,bytes=True)[...,:3].copy()
            rgb[~mask] = [222,225,228]
            file = Path(td)/f"panel{i}.png"
            Image.fromarray(rgb).save(file)
            meta["png_sha256"]=sha(file)
            with scene.group(f"map-{i+1}"):
                scene.label(x+side/2,top-9,meta["title"],9,True,max_w=side)
                scene.picture(x,top,side,h,file)
        with scene.group("shared-scale"):
            bar = Path(td)/"bar.png"
            barw = round(6*min(W*.73,232.))
            bwidth,barh = barw/6,30
            values = np.broadcast_to(np.linspace(0,1,barw),(barh,barw))
            Image.fromarray(palette(values,bytes=True)[...,:3]).save(bar)
            bx,by=(W-bwidth)/2,top+h+7
            scene.picture(bx,by,bwidth,5,bar)
            ticks = np.linspace(lo,hi,a.ticks)
            labels = [f"{v:.6g}".replace("-","−") for v in ticks]
            if len(set(labels)) != len(ticks):
                raise ValueError("Ticks would print identically; rescale the units")
            info["ticks"]=ticks.tolist()
            for j,label in enumerate(labels):
                xx=bx+j*bwidth/(a.ticks-1)
                scene.path([(xx,by+5),(xx,by+7)],"#253344",.55,guard=True)
                scene.label(xx,by+12.5,label,8)
            note = a.label+("   ·   "+a.mask_note if not mask.all() else "")
            info["visible_label"] = note
            scene.label(W/2,by+26,note,8.6,max_w=W-12)
        files = scene.save(a.out,pptx=a.pptx,dpi=a.dpi)
    info["outputs"] = {p.name:sha(p) for p in files}
    with manifest.open("x",encoding="utf-8") as fp:
        json.dump(info,fp,indent=2,ensure_ascii=False,allow_nan=False)
        fp.write("\n")
    print("Manifest:",manifest)
    print("Source resolution: %.1f ppi. Values outside scale: %s" %
          (info["source_ppi"],[v["clipped"] for v in info["panels"]]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--out",type=Path,required=True,help="New file stem (no extension)")
    p.add_argument("--panel",action="append",required=True,help="Repeat 'Title=key' in display order")
    p.add_argument("--scale",nargs=2,type=float,required=True,metavar=("LOW","HIGH"))
    p.add_argument("--sample",required=True,help="Sample ID and experimental setting, stored in JSON")
    p.add_argument("--label",required=True,help="Colorbar quantity and unit")
    p.add_argument("--heading",help="Separate caption or formula in plain text; verify independently")
    p.add_argument("--ticks",type=int,choices=range(2,10),default=3,help="Number of linear colorbar ticks")
    p.add_argument("--dpi",type=int,default=360,help="PNG export resolution, not raw-array resolution")
    p.add_argument("--mask-note",default="gray = masked",help="Visible caption for unused pixels")
    p.add_argument("--mask",help="Optional key. Only value 1 included")
    p.add_argument("--width-mm",type=float,default=170)
    p.add_argument("--cmap",default="viridis")
    p.add_argument("--allow-clip",action="store_true")
    p.add_argument("--verify-difference",action="store_true",help="Check scalar map 1 minus map 2 equals map 3")
    p.add_argument("--atol",type=float,default=1e-6,help="Absolute tolerance for scalar identity (rtol=0)")
    p.add_argument("--pptx",action="store_true")
    p.add_argument("--regular",type=Path)
    p.add_argument("--bold",type=Path)
    try:
        draw(p.parse_args())
    except Exception as exc:
        print("%s: %s" % (type(exc).__name__,exc),file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
