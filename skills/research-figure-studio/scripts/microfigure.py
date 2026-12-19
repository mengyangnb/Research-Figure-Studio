"""Named Python objects over paper_scene. Sizes and coordinates are in print points."""
from collections import OrderedDict
from hashlib import sha256
from pathlib import Path
from math import isfinite
import inspect
import json
import re
from paper_scene import Scene, family, pm, TTFont

ANCHOR_OFFSETS = {"c":(0,0), "n":(0,-.5), "s":(0,.5), "w":(-.5,0), "e":(.5,0),
         "nw":(-.5,-.5), "ne":(.5,-.5), "sw":(-.5,.5), "se":(.5,.5)}
COMMON = {"x","y","parent","z"}
SHAPE = {"w","h","fill","stroke","lw","shadow","lift"}
OPTIONS = {
    "rect":SHAPE, "encoder":SHAPE | {"flip","taper"}, "dot":SHAPE,
    "grid":SHAPE | {"rows","cols","selected","highlight","gap","layers","step","back","cells"},
    "label":{"text","size","bold","italic","color","align","max_w","script_scale"},
    "image":{"w","h","file","source"},
    "path":{"points","stroke","lw","fill","dash","guard","arrow"},
    "link":{"a","b","a_offset","b_offset","route","via","gap","stroke","lw","dash","arrow","z"}
}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _where():
    frame = inspect.currentframe().f_back.f_back
    return f"{Path(frame.f_code.co_filename).name}:{frame.f_lineno}"


def _bbox(parts):
    return [fn(p["bounds"][i] for p in parts) for i,fn in enumerate([min,min,max,max])]


def _point(x):
    if not isinstance(x,(int,float)) or not isfinite(x):
        raise ValueError(f"Expected a finite coordinate, got {x!r}")
    return float(x)


def _resolve(root, value):
    root=Path(root).resolve()
    p=(root/value).resolve()
    if Path(value).is_absolute() or not p.is_relative_to(root) or not p.is_file():
        raise ValueError("Use a project-relative asset file: "+str(value))
    return p


def _digest(item):
    return sha256(json.dumps(item,ensure_ascii=False,sort_keys=True,allow_nan=False).encode("utf-8")).hexdigest()


def _font_variants(regular,bold):
    f=Path(regular)
    candidates = [(f.with_name("timesi.ttf"),f.with_name("timesbi.ttf"))] if f.stem.lower()=="times" else []
    if f.name.endswith("-Regular.ttf"):
        candidates.append((f.with_name(f.stem[:-8]+"-Italic.ttf"),f.with_name(f.stem[:-8]+"-BoldItalic.ttf")))
    candidates.extend([(f.with_name(f.stem+" Italic.ttf"),Path(bold).with_name(Path(bold).stem+" Italic.ttf")),
                       (f.with_name(f.stem+"-Italic.ttf"),f.with_name(f.stem+"-BoldItalic.ttf"))])
    return next((pair for pair in candidates if all(p.is_file() for p in pair)),(None,None))


def _tokens(s,italic):
    """Just three inline forms. Use explicit objects for complicated math."""
    start=0
    for m in re.finditer(r"\*([^*\n]+)\*|([_^])\{([^{}\n]+)\}",s):
        if m.start()>start:
            yield "run",s[start:m.start()],italic
        if m[1]:
            yield "run",m[1],True
        else:
            yield ("sub" if m[2]=="_" else "sup"),m[3],m[3].isalpha() or italic
        start=m.end()
    if start<len(s):
        yield "run",s[start:],italic


class Figure:
    """Coordinates are centers, or offsets from the center of a named parent."""
    def __init__(self,width,height,title,colors,sizes,root=".",fonts=None):
        self.w,self.h,self.title=_point(width),_point(height),title
        self.colors,self.sizes=dict(colors),dict(sizes)
        self.root=Path(root).resolve()
        self.fonts=tuple(fonts or ())
        if len(self.fonts) not in (0,2,4):
            raise ValueError("Supply regular/bold and optionally italic/bold italic font files")
        self.nodes=OrderedDict()
        self.locations={}
        self.adjustments={}
        self.overrides={}
        self.alignment={}
        self._reset()

    def _reset(self):
        self.p=Scene(self.w,self.h,self.title,*self.fonts[:2])
        self._faces={0:self.p.fonts[0],1:self.p.fonts[1]}
        self._files=self.fonts[2:] or _font_variants(*(f.face.filename for f in self.p.fonts))
        self._resolved={}
        self._used=set()

    def _face(self,bold,italic):
        key=int(bold)+2*int(italic)
        if key not in self._faces:
            f=self._files[int(bold)]
            if not f:
                raise ValueError("Supply true italic and bold italic faces in FONTS to use italic labels")
            font=TTFont("Variant"+self.p.fonts[0].fontName+str(key),str(f),validate=0)
            pm.registerFont(font)
            self._faces[key]=font
        return self._faces[key]

    def _color(self,key):
        if key is None:
            return None
        v=self.colors.get(key,key)
        if not HEX.fullmatch(str(v)):
            raise ValueError(f"Unknown role or color: {key!r}")
        return v.upper()

    def _size(self,key):
        val=_point(self.sizes.get(key,key))
        if val<=0:
            raise ValueError("Text size must be positive")
        return val

    def _check(self,name,kind,data):
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*",name) or "--" in name:
            raise ValueError("Use unique ASCII names without --: "+name)
        if kind not in OPTIONS:
            raise ValueError("Unknown shape "+kind)
        unknown=set(data)-(OPTIONS[kind] | (COMMON if kind!="link" else set()))
        if unknown:
            raise ValueError(f"{name}: unsupported {sorted(unknown)}")
        if kind in {"rect","encoder","grid","dot","image"}:
            if min(_point(data["w"]),_point(data["h"]))<=0:
                raise ValueError("Non-positive size for "+name)
        if kind=="dot" and data["w"]!=data["h"]:
            raise ValueError("A dot needs equal w and h")
        if kind=="label" and (not data["text"].strip() or "\n" in data["text"]):
            raise ValueError("Use one object per non-empty line")
        if kind=="link" and data.get("route","direct") not in ("direct","x","y","hv","vh"):
            raise ValueError("Unknown route")

    def _put(self,name,kind,d,where):
        if name in self.nodes:
            raise ValueError("Duplicate ID "+name)
        self._check(name,kind,d)
        self.nodes[name]=(kind,d)
        self.locations[name]=where

    def add(self,name,kind,x,y,**options):
        if kind=="link":
            raise ValueError("Use link()")
        self._put(name,kind,dict(x=x,y=y,**options),_where())
        return self

    def link(self,name,a,b,**options):
        self._put(name,"link",dict(a=a,b=b,**options),_where())
        return self

    def _change(self,name,fields,where):
        base,sep,detail=name.partition("--")
        kind,d=self.nodes[base]
        if sep:
            self.overrides.setdefault(name,{}).update(fields)
        else:
            self._check(name,kind,{**d,**fields})
            d.update(fields)
        self.adjustments.setdefault(base,[]).append(where)
        self._resolved.clear()

    def edit(self,name,**fields):
        self._change(name,fields,_where())
        return self

    def move(self,name,dx=0,dy=0):
        if "--" in name:
            d=self.overrides.get(name,{})
            self._change(name,dict(dx=d.get("dx",0)+dx,dy=d.get("dy",0)+dy),_where())
        else:
            kind,d=self.nodes[name]
            if kind=="link":
                raise ValueError("Move endpoints or edit the routing of a link")
            for axis,delta in (("x",dx),("y",dy)):
                if delta and (name,axis) in self.alignment:
                    raise ValueError(f"{name}.{axis} follows an alignment; change its offset instead")
            self._change(name,dict(x=d["x"]+dx,y=d["y"]+dy),_where())
        return self

    def align(self,name,target,axis="x",offset=0):
        if axis not in ("x","y") or name==target or self.nodes[name][0]=="link" or self.nodes[target][0]=="link":
            raise ValueError("Align named objects on x or y")
        self.alignment[name,axis]=(target,_point(offset))
        self.adjustments.setdefault(name,[]).append(_where())
        self._resolved.clear()
        return self

    def _coord(self,name,axis,trail=()):
        key=name,axis
        if key in self._resolved:
            return self._resolved[key]
        if key in trail:
            raise ValueError("Anchor cycle at "+name)
        kind,d=self.nodes[name]
        if kind=="link":
            raise ValueError("A connector cannot anchor a shape")
        target,offset=self.alignment.get(key,(d.get("parent"),d[axis]))
        ans=_point(offset)+(self._coord(target,axis,trail+(key,)) if target else 0)
        self._resolved[key]=ans
        return ans

    def center(self,name):
        return (self._coord(name,"x"),self._coord(name,"y"))

    def _detail(self,key,allowed):
        uid=self.p.current+"--"+key
        self._used.add(uid)
        d=self.overrides.get(uid,{})
        bad=set(d)-set(allowed)
        if bad:
            raise ValueError(f"{uid}: unsupported detail {bad}")
        return d

    def _tag(self,key):
        self.p.groups[self.p.current][-1]["uid"]=self.p.current+"--"+key

    def _label(self,x,y,d):
        p=self.p
        default=self._size(d.get("size","body"))
        scale=d.get("script_scale",.78)
        items=[]
        counts={"run":0,"sub":0,"sup":0}
        for token,frag,it in _tokens(d["text"],d.get("italic",False)):
            counts[token]+=1
            key=token+str(counts[token])
            over=self._detail(key,("text","italic","bold","size","color","dx","dy"))
            size=self._size(over.get("size",default*(1 if token=="run" else scale)))
            bold=over.get("bold",d.get("bold",False))
            italic=over.get("italic",it)
            face=self._face(bold,italic)
            text=over.get("text",frag)
            if not text or "\n" in text:
                raise ValueError("Empty run or new line in "+p.current)
            width=pm.stringWidth(text,face.fontName,size)
            dy={"run":0,"sub":.22,"sup":-.32}[token]*default
            attrs=dict(size=size,bold=bold,italic=italic,face=face,anchor="start",
                       color=self._color(over.get("color",d.get("color","#000000"))))
            items.append((key,text,width,over.get("dx",0),over.get("dy",0)+dy,attrs))
        total=sum(q[2] for q in items)
        if d.get("max_w") is not None and total>d["max_w"]+.001:
            raise ValueError(f'{p.current}: needs {total:.2f} pt, available {d["max_w"]:.2f}')
        x-=total*{"start":0,"middle":.5,"end":1}[d.get("align","middle")]
        before=len(p.boxes)
        for key,text,width,dx,dy,attrs in items:
            if text.strip():
                # Some SVG viewers and slide editors trim leading or trailing spaces.
                prefix=text[:len(text)-len(text.lstrip(" "))]
                advance=pm.stringWidth(prefix,attrs["face"].fontName,attrs["size"])
                p.label(x+dx+advance,y+dy,text.strip(" "),**attrs)
                self._tag(key)
            x+=width
        del p.boxes[before:]
        bounds=_bbox(p.groups[p.current])
        if d.get("max_w") is not None and bounds[2]-bounds[0]>d["max_w"]+.001:
            raise ValueError(f"{p.current}: shifted label exceeds its width")
        p.boxes.append((bounds,d["text"],"text"))

    def _shape(self,kind,x,y,d):
        p=self.p
        w,h=d["w"],d["h"]
        l,t=x-w/2,y-h/2
        if kind=="image":
            if not str(d.get("source","")).strip():
                raise ValueError("Identify the source of each image")
            p.picture(l,t,w,h,_resolve(self.root,d["file"]))
            self._tag("pixels")
            return
        def cell(key,u,v,ww,hh,fill,stroke=None,lw=.5,form="rect"):
            e=self._detail(key,("dx","dy","fill","stroke","lw","w","h"))
            ww,hh=e.get("w",ww),e.get("h",hh)
            if min(ww,hh)<=0:
                raise ValueError("Invalid cell geometry in "+p.current)
            u+=e.get("dx",0)
            v+=e.get("dy",0)
            col=self._color(e.get("fill",fill))
            line=self._color(e.get("stroke",stroke))
            pen=e.get("lw",lw)
            if not col and not line:
                raise ValueError("Invisible object in "+p.current)
            if form=="encoder":
                a=d.get("taper",.16)*hh
                b,c=(0,a) if d.get("flip") else (a,0)
                p.path([(u,v+b),(u+ww,v+c),(u+ww,v+hh-c),(u,v+hh-b)],stroke=line,lw=pen,fill=col)
            elif form=="dot":
                if ww!=hh:
                    raise ValueError("Dot diameter mismatch")
                p.dot(u+ww/2,v+hh/2,ww/2,col,line,pen)
            else:
                p.rect(u,v,ww,hh,col,line,pen)
            self._tag(key)
        fill=d.get("fill","#FFFFFF")
        stroke=d.get("stroke")
        pen=d.get("lw",.5)
        if d.get("shadow"):
            u,v=d.get("lift",[1.4,1.6])
            cell("shadow",l+u,t+v,w,h,d["shadow"],form=kind)
        if kind!="grid":
            cell("body",l,t,w,h,fill,stroke,pen,kind)
            return
        nr,nc=d.get("rows",4),d.get("cols",4)
        gap=d.get("gap",.55)
        layers=d.get("layers",1)
        if min(nr,nc,layers)<1 or gap<0:
            raise ValueError("Grid size, gap or layer count")
        selected=set(d.get("selected",[]))
        if selected-set(range(1,nr+1)):
            raise ValueError("Rows use one-based indices")
        for i in reversed(range(1,layers)):
            shift=d.get("step",1.7)*i
            cell(f"back{i}",l+shift,t-shift,w,h,d.get("back",fill),stroke,pen)
        cw,ch=(w-(nc-1)*gap)/nc,(h-(nr-1)*gap)/nr
        allowed=set()
        for i in range(nr):
            for j in range(nc):
                key=f"r{i+1}c{j+1}"
                allowed.add(key)
                color=d["highlight"] if i+1 in selected else fill
                color=d.get("cells",{}).get(key,color)
                cell(key,l+j*(cw+gap),t+i*(ch+gap),cw,ch,color)
        if set(d.get("cells",{}))-allowed:
            raise ValueError("Unknown grid cell in "+p.current)
        if stroke:
            cell("frame",l,t,w,h,None,stroke,pen)

    def _anchor(self,expr,gap):
        key,port=expr.rsplit(".",1)
        name,sep,detail=key.partition("--")
        kind,d=self.nodes[name]
        if kind=="link":
            raise ValueError("Use a node for a junction")
        x,y=self.center(name)
        dx,dy=ANCHOR_OFFSETS[port]
        if sep or kind in {"label","path"}:
            items=[q for q in self.p.groups[name] if not sep or q["uid"]==key]
            if not items:
                raise ValueError("Missing anchor "+expr)
            l,t,r,b=_bbox(items)
            return ((l+r)/2+dx*(r-l+2*gap),(t+b)/2+dy*(b-t+2*gap))
        return x+dx*(d["w"]+2*gap),y+dy*(d["h"]+2*gap)

    def _line(self,kind,d):
        islink=kind=="link"
        if islink:
            gap=d.get("gap",1.2)
            def shifted(k,pad):
                u,v=self._anchor(d[k],_point(pad))
                du,dv=d.get(k+"_offset",(0,0))
                return u+_point(du),v+_point(dv)
            g1,g2=gap if isinstance(gap,(tuple,list)) else (gap,gap)
            start=shifted("a",g1)
            end=shifted("b",g2)
            control=[tuple(q) for q in d.get("via",[])]
            route=d.get("route","direct")
            if route in ("x","y","hv","vh"):
                if control:
                    raise ValueError("Use either via or a midpoint route")
                u,v=start
                a,b=end
                if a!=u and b!=v:
                    control={"x":[((u+a)/2,v),((u+a)/2,b)],
                             "y":[(u,(b+v)/2),(a,(b+v)/2)],
                             "hv":[(a,v)],"vh":[(u,b)]}[route]
            points=[start]+control+[end]
        else:
            x,y=self.center(self.p.current)
            points=[(x+u,y+v) for u,v in d["points"]]
        points=[q for j,q in enumerate(points) if j==0 or q!=points[j-1]]
        self.p.path(points,self._color(d.get("stroke","#243747")),d.get("lw",.8),d.get("dash",False),
                    self._color(d.get("fill")),d.get("arrow",3.4 if islink else 0),islink or d.get("guard",False))
        self._tag("line")

    def build(self):
        self._reset()
        p=self.p
        for links in (False,True):
            for name,(kind,d) in self.nodes.items():
                if (kind=="link")!=links:
                    continue
                with p.group(name):
                    try:
                        if kind in ("link","path"):
                            self._line(kind,d)
                        elif kind=="label":
                            self._label(*self.center(name),d)
                        else:
                            self._shape(kind,*self.center(name),d)
                    except Exception as err:
                        raise ValueError(f"{self.locations[name]} {name}: {err}") from err
        extra=set(self.overrides)-self._used
        if extra:
            raise ValueError("Unknown or obsolete detail: "+str(sorted(extra)))
        def order(name):
            kind,d=self.nodes[name]
            return d.get("z",{"link":5,"label":20}.get(kind,10))
        p.groups={k:p.groups[k] for k in sorted(self.nodes,key=order)}
        p.check()
        return p

    def index(self):
        p=self.p
        content=dict(schema=1,title=self.title,canvas_pt=[self.w,self.h],colors=self.colors,
                     sizes_pt=self.sizes,fonts={},objects={})
        for k,f in self._faces.items():
            content["fonts"][k]=dict(family=family(f),name=Path(f.face.filename).name,
                                      sha256=sha256(Path(f.face.filename).read_bytes()).hexdigest())
        for idx,(name,group) in enumerate(p.groups.items()):
            kind,d=self.nodes[name]
            parts={}
            for item in group:
                clean={k:v for k,v in item.items() if k not in ("raw","font","uid")}
                if item["kind"]=="text":
                    slot=int(item["bold"])+2*int(item["italic"])
                    clean["font"]=content["fonts"][slot]["sha256"]
                elif item["kind"]=="image":
                    clean["sha256"]=sha256(item["raw"]).hexdigest()
                clean["digest"]=_digest(clean)
                parts[item["uid"]]=clean
            content["objects"][name]=dict(kind=kind,order=idx,source=self.locations[name],
                edits=self.adjustments.get(name,[]),spec=d,bounds=_bbox(group),parts=parts,
                overrides={k.split("--",1)[1]:v for k,v in self.overrides.items() if k.startswith(name+"--")},
                center=None if kind=="link" else self.center(name),
                align={a:ss for (n,a),ss in self.alignment.items() if n==name})
        return content

    def save(self,stem,pptx=False,dpi=360):
        manifest=Path(str(stem)+".elements.json")
        if manifest.exists() or manifest.is_symlink():
            raise FileExistsError(manifest)
        scene=self.build()
        data=self.index()
        json.dumps(data,allow_nan=False)
        paths=scene.save(stem,pptx=pptx,dpi=dpi)
        data["preview_sha256"]=sha256(paths[2].read_bytes()).hexdigest()
        with manifest.open("x",encoding="utf-8") as f:
            f.write(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
        return paths+[manifest]
