#!/usr/bin/env python3
"""Inspect small regions of a reference screenshot. No edits to the input file."""
import argparse
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from PIL import Image


def hexcode(rgb):
    return "#%02X%02X%02X" % tuple(rgb)


def luminance(rgb):
    s = [q/255 for q in rgb]
    c = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in s]
    return sum(x*y for x,y in zip(c,(.2126,.7152,.0722)))


def regions(a):
    named = {}
    for v in a.declared:
        role,sep,code = v.partition("=")
        if not sep or not re.fullmatch("#[0-9a-fA-F]{6}",code) or role in named:
            raise ValueError("Use a unique --declared 'role=#RRGGBB'")
        named[role]=code.upper()
    result = {}
    with Image.open(a.file) as im:
        if im.mode not in ("RGB","RGBA","P","L","LA"):
            raise ValueError("Use an RGB screenshot")
        icc=im.info.get("icc_profile")
        profile="sRGB" if "srgb" in im.info else "untagged, assumed sRGB"
        if icc:
            from PIL import ImageCms
            src=ImageCms.ImageCmsProfile(BytesIO(icc))
            target=ImageCms.createProfile("sRGB")
            profile=ImageCms.getProfileName(src).strip()+" converted to sRGB for measurement"
        for box in a.region:
            role,sep,v=box.partition("=")
            if not sep or not role or role in result:
                raise ValueError("Use a unique --region 'role=left,top,right,bottom'")
            l,t,r,b=map(int,v.split(","))
            if not (0<=l<r<=im.width and 0<=t<b<=im.height):
                raise ValueError("Region outside source: "+role)
            patch=im.crop((l,t,r,b)).convert("RGBA")
            alpha=patch.getchannel("A")
            patch=patch.convert("RGB")
            if icc:
                patch=ImageCms.profileToProfile(patch,src,target,outputMode="RGB")
            freq=Counter(c for c,v in zip(patch.getdata(),alpha.getdata()) if v==255)
            if not freq:
                raise ValueError("No opaque pixels in "+role)
            total=sum(freq.values())
            mode,count=freq.most_common(1)[0]
            near=sum(n for c,n in freq.items() if max(abs(x-y) for x,y in zip(mode,c))<=6)
            declared=named.pop(role,None)
            choice=declared or hexcode(mode)
            y=luminance(bytes.fromhex(choice[1:]))
            result[role]=dict(box=[l,t,r,b],opaque_pixels=total,
                mode=hexcode(mode),exact_fraction=round(count/total,4),
                within_6_per_channel=round(near/total,4),
                candidates=[hexcode(c) for c,n in freq.most_common(3)],
                declared=declared,selected=choice,
                contrast_black=round((y+.05)/.05,2),contrast_white=round(1.05/(y+.05),2))
        if named:
            raise ValueError("Missing regions: "+", ".join(named))
        return dict(dimensions_px=im.size,profile=profile,roles=result)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    p.add_argument("--region",action="append",required=True,help="NAME=X0,Y0,X1,Y1 in source pixels")
    p.add_argument("--declared",action="append",default=[],help="NAME=#RRGGBB for a user-supplied color")
    try:
        print(json.dumps(regions(p.parse_args()),indent=2,ensure_ascii=False))
    except Exception as e:
        print("%s: %s" % (type(e).__name__,e),file=sys.stderr)
        sys.exit(2)
