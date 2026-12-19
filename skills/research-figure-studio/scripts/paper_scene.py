"""Optional paper-figure primitives, in final printed points. See assets/lag_figure.py."""
from base64 import b64encode
from contextlib import contextmanager
from html import escape
from itertools import combinations, count
from io import BytesIO
from math import hypot, isfinite
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

_SERIAL = count()


def font_pair(regular, bold):
    if bool(regular) != bool(bold):
        raise ValueError("Specify both TrueType files or neither")
    choices = [(regular, bold)] if regular else [
        ("/System/Library/Fonts/Supplemental/Times New Roman.ttf",
         "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"),
        ("C:/Windows/Fonts/times.ttf", "C:/Windows/Fonts/timesbd.ttf"),
        ("/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSerif-Bold.ttf"),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")]
    for pair in choices:
        if all(Path(q).is_file() for q in pair):
            fonts = [TTFont("Paper%d" % next(_SERIAL), str(f), validate=0) for f in pair]
            for f in fonts:
                pm.registerFont(f)
            return fonts
    raise FileNotFoundError("Supply TrueType regular and bold font paths")


def family(font):
    val = font.face.familyName
    return val.decode() if isinstance(val, bytes) else val


def crosses(a, b, rect):
    """Segment/rectangle intersection, not just intersecting bounding boxes."""
    lo, hi = 0., 1.
    for j in (0, 1):
        start, delta = a[j], b[j] - a[j]
        left, right = rect[j], rect[j+2]
        if delta == 0:
            if start < left or start > right:
                return False
        else:
            s, t = (left - start) / delta, (right - start) / delta
            lo, hi = max(lo, min(s, t)), min(hi, max(s, t))
        if lo > hi:
            return False
    return True


def touch(lhs, rhs, pad):
    return all(max(lhs[j], rhs[j]) < min(lhs[j+2], rhs[j+2])+pad for j in (0,1))


def head(points, size):
    (x,y), (u,v) = points[-2:]
    n = hypot(u-x, v-y)
    if n < size:
        raise ValueError("Last segment too short for arrow")
    dx, dy = (u-x)*size/n, (v-y)*size/n
    return [(u,v),(u-dx-.4*dy,v-dy+.4*dx),(u-dx+.4*dy,v-dy-.4*dx)]


class Scene:
    """A flat list of named, movable groups. Origin top left. Draw labels last."""
    def __init__(self, width, height, title, regular=None, bold=None):
        self.w, self.h, self.title = width, height, title
        if min(width,height) <= 0:
            raise ValueError("Canvas must be positive")
        self.fonts = font_pair(regular, bold)
        self.groups, self.current = {}, None
        self.boxes, self.lines = [], []

    @contextmanager
    def group(self, name):
        if self.current or name in self.groups or not re.fullmatch("[A-Za-z][A-Za-z0-9_-]*", name):
            raise ValueError("Use distinct, nonnested group IDs: " + name)
        self.groups[name], self.current = [], name
        try:
            yield self
        finally:
            self.current = None

    def _add(self, kind, bounds, **data):
        if not self.current:
            raise ValueError("Each object needs a named group")
        l,t,r,b = bounds
        if (not all(isfinite(v) for v in bounds) or min(l,t) < 0 or
                r > self.w or b > self.h or l > r or t > b):
            raise ValueError("Outside canvas in %s: %s %s" % (self.current, kind, bounds))
        self.groups[self.current].append(dict(kind=kind, bounds=bounds, **data))

    def label(self,x,y,text,size=8,bold=False,anchor="middle",max_w=None,color="#000000",face=None,italic=False):
        """Single line, optically centered vertically. Missing characters are errors."""
        f = face or self.fonts[int(bold)]
        absent = sorted({c for c in text if not f.face.charToGlyph.get(ord(c))})
        if absent or not text.strip() or size <= 0:
            raise ValueError("Empty, invalid or missing glyphs %r in %s (%s)" % (absent,text,family(f)))
        w = pm.stringWidth(text, f.fontName, size)
        if max_w is not None and w > max_w:
            raise ValueError("Label %s needs %.2f pt, only %.2f available" % (text,w,max_w))
        left = x - {"start":0,"middle":.5,"end":1}[anchor]*w
        up, down = pm.getAscentDescent(f.fontName, size)
        baseline = y + (up+down)/2
        bounds = (left,baseline-up,left+w,baseline-down)
        self.boxes.append((bounds,text,"text"))
        self._add("text",bounds,x=left,y=y,base=baseline,text=text,size=size,
                  bold=bold,font=f,color=color,italic=bool(italic))

    def rect(self,x,y,w,h,fill,stroke=None,lw=.5):
        a = lw/2 if stroke else 0
        self._add("rect",(x-a,y-a,x+w+a,y+h+a),x=x,y=y,w=w,h=h,fill=fill,stroke=stroke,lw=lw)

    def dot(self,x,y,r,fill,stroke=None,lw=.5):
        a = r+(lw/2 if stroke else 0)
        self._add("dot",(x-a,y-a,x+a,y+a),x=x,y=y,r=r,fill=fill,stroke=stroke,lw=lw)

    def path(self,points,stroke="#1F2933",lw=.8,dash=False,fill=None,arrow=0,guard=False):
        """Polygon if fill is supplied. Straight arrows are native PPTX connectors."""
        pts = list(points)
        if len(pts)<2 or not (stroke or fill) or (arrow and (fill or not stroke)):
            raise ValueError("Invalid line or polygon")
        tip = head(pts,arrow) if arrow else []
        if guard or arrow:
            for a,b in zip(pts,pts[1:]):
                self.lines.append((a,b,self.current,lw/2))
            for a,b in zip(tip,tip[1:]+tip[:1]):
                self.lines.append((a,b,self.current,0))
        xx,yy = zip(*(pts+tip))
        m = lw/2 if stroke else 0
        self._add("path",(min(xx)-m,min(yy)-m,max(xx)+m,max(yy)+m),
                  pts=pts,stroke=stroke,fill=fill,lw=lw,dash=dash,tip=tip)

    def picture(self,x,y,w,h,path):
        """Preserve a real PNG/JPEG as one object with its aspect ratio."""
        from PIL import Image
        raw = Path(path).read_bytes()
        with Image.open(BytesIO(raw)) as im:
            if im.format not in ("PNG","JPEG") or abs(w*im.height-h*im.width) > .003*w*im.height:
                raise ValueError("Use undistorted PNG or JPEG: " + str(path))
            mime = Image.MIME[im.format]
        bounds = (x,y,x+w,y+h)
        self.boxes.append((bounds,str(path),"image"))
        self._add("image",bounds,x=x,y=y,w=w,h=h,raw=raw,mime=mime)

    def check(self,pad=.6):
        if not self.groups or any(not objs for objs in self.groups.values()):
            raise ValueError("Empty scene or group")
        for (a,u,k),(b,v,m) in combinations(self.boxes,2):
            if "text" in (k,m) and touch(a,b,pad):
                raise ValueError("Check overlap between %r and %r" % (u,v))
        for (l,t,r,b),name,k in self.boxes:
            if k != "text":
                continue
            for p,q,g,radius in self.lines:
                a = pad+radius
                if crosses(p,q,(l-a,t-a,r+a,b+a)):
                    raise ValueError("Connector in %s hits label %r" % (g,name))

    def save(self,stem,pptx=False,dpi=360):
        """Create fresh sibling files. No clobbering previously edited outputs."""
        self.check()
        base = Path(stem)
        base.parent.mkdir(parents=True, exist_ok=True)
        paths = [Path(str(base)+"."+ext) for ext in (["svg","pdf","png"] + (["pptx"] if pptx else []))]
        for f in paths:
            if f.exists() or f.is_symlink():
                raise FileExistsError("Use a new output stem: " + str(f))
        with TemporaryDirectory(dir=base.parent) as temp:
            wd = Path(temp)
            self._print(wd/"paper.pdf",wd/"paper.svg")
            import fitz
            with fitz.open(str(wd/"paper.pdf")) as doc:
                doc[0].get_pixmap(dpi=dpi,alpha=False).save(str(wd/"paper.png"))
            if pptx:
                from slide_scene import write_slide
                write_slide(self,wd/"paper.pptx")
            for f in paths:
                with f.open("xb") as out:
                    out.write((wd/("paper"+f.suffix)).read_bytes())
        return paths

    def _print(self,pdf,svg):
        from reportlab.lib.utils import ImageReader
        c = Canvas(str(pdf),pagesize=(self.w,self.h),initialFontName=self.fonts[0].fontName,invariant=True)
        c.setTitle(self.title)
        lines = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                 f'width="{self.w}pt" height="{self.h}pt" viewBox="0 0 {self.w} {self.h}" '
                 'stroke-linejoin="round" role="img">',
                 '<title>'+escape(self.title)+'</title>',
                 f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>']
        def curve(points,closed,stroke,fill,attrs):
            p = c.beginPath()
            p.moveTo(points[0][0],self.h-points[0][1])
            for x,y in points[1:]:
                p.lineTo(x,self.h-y)
            if closed:
                p.close()
            c.drawPath(p,stroke=int(bool(stroke)),fill=int(bool(fill)))
            name = "polygon" if closed else "polyline"
            coords = " ".join(f"{x:.5f},{y:.5f}" for x,y in points)
            lines.append(f'<{name} points="{coords}" {attrs}/>')
        for key,group in self.groups.items():
            lines.append(f'<g id="{key}">')
            for a in group:
                uid = a.get("uid")
                ident = f' id="{uid}"' if uid else ""
                it = ' font-style="italic"' if a.get("italic") else ""
                k = a["kind"]
                x,y = a.get("x"),a.get("y")
                w,h = a.get("w"),a.get("h")
                if k=="text":
                    f,sz,v,col = a["font"],a["size"],a["text"],a["color"]
                    c.setFont(f.fontName,sz)
                    c.setFillColor(HexColor(col))
                    c.drawString(x,self.h-a["base"],v)
                    ff = escape(family(f),quote=True)
                    wt = 700 if a["bold"] else 400
                    lines.append(f'<text{ident}{it} xml:space="preserve" x="{x}" y="{a["base"]}" fill="{col}" font-family="{ff}" '
                                 f'font-weight="{wt}" font-size="{sz}">{escape(v)}</text>')
                    continue
                if k=="image":
                    c.drawImage(ImageReader(BytesIO(a["raw"])),x,self.h-y-h,w,h,mask="auto")
                    uri = b64encode(a["raw"]).decode()
                    lines.append(f'<image{ident} x="{x}" y="{y}" width="{w}" height="{h}" '
                                 f'xlink:href="data:{a["mime"]};base64,{uri}"/>')
                    continue
                color,bg,lw = a["stroke"],a["fill"],a["lw"]
                if color:
                    c.setStrokeColor(HexColor(color))
                if bg:
                    c.setFillColor(HexColor(bg))
                c.setLineWidth(lw)
                c.setLineJoin(1)
                dash = [3,2] if a.get("dash") else []
                c.setDash(dash)
                props = f'fill="{bg or "none"}" stroke="{color or "none"}" stroke-width="{lw}"'
                if dash:
                    props+=' stroke-dasharray="3 2"'
                options = dict(stroke=int(bool(color)),fill=int(bool(bg)))
                if k=="rect":
                    c.rect(x,self.h-y-h,w,h,**options)
                    lines.append(f'<rect{ident} x="{x}" y="{y}" width="{w}" height="{h}" {props}/>')
                elif k=="dot":
                    r=a["r"]
                    c.circle(x,self.h-y,r,**options)
                    lines.append(f'<circle{ident} cx="{x}" cy="{y}" r="{r}" {props}/>')
                elif k=="path":
                    curve(a["pts"],bool(bg),color,bg,props+ident)
                    if a["tip"]:
                        c.setFillColor(HexColor(color))
                        tipid = f' id="{uid}--tip"' if uid else ""
                        curve(a["tip"],True,None,color,f'fill="{color}" stroke="none"{tipid}')
            lines.append("</g>")
        c.showPage()
        c.save()
        svg.write_text("\n".join(lines+["</svg>"])+"\n",encoding="utf-8")
