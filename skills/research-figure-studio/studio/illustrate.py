"""Native, addressable scientific illustrations. Python 3.9+, no third party imports.

Objects use document points at their initial size. Every mark has a stable
name; scale the entire illustration via w/h, or override individual marks.
"""
from math import cos, sin, radians, pi, isfinite, hypot
from collections.abc import Mapping

BLUE="#356D95"
WARM="#CC592B"

def _n(v):
    v=float(v)
    if not isfinite(v):
        raise ValueError("Non-finite coordinate")
    return round(v,5)


class Art:
    """An illustration in local coordinates [0,w] x [0,h], centred at x,y."""
    def __init__(self,key,x,y,w,h,fill=BLUE,highlight=WARM,stroke="#213846",**fields):
        self.marks=[]
        self.ids=set()
        self.node=dict(id=key,kind="vector",x=x,y=y,w=w,h=h,view=[w,h],
                       fill=fill,highlight=highlight,stroke=stroke,marks=self.marks,**fields)

    def add(self,name,**mark):
        if name in self.ids:
            raise ValueError("Duplicate mark: "+name)
        self.ids.add(name)
        self.marks.append(dict(id=name,**mark))
        return self

    def dot(self,key,x,y,d,fill="@fill",*,height=None,**style):
        return self.add(key,kind="dot",x=_n(x),y=_n(y),w=_n(d),
                        h=_n(d if height is None else height),fill=fill,**style)

    def rect(self,key,x,y,w,h,fill="@fill",**style):
        return self.add(key,kind="rect",x=_n(x),y=_n(y),w=_n(w),h=_n(h),fill=fill,**style)

    def poly(self,key,points,fill="@fill",**style):
        return self.add(key,kind="path",points=[[_n(x),_n(y)] for x,y in points],fill=fill,**style)

    def line(self,key,points,stroke="@stroke",lw=.65,**style):
        return self.poly(key,points,"",stroke=stroke,lw=lw,**style)

    def curve(self,key,p0,p1,p2,p3,stroke="@stroke",lw=.65,steps=32,**style):
        """Cubic with two control handles, sampled to the same vector path on every backend."""
        return self.line(key,bezier(p0,p1,p2,p3,steps),stroke,lw,**style)


def bezier(a,b,c,d,steps=32):
    if not isinstance(steps,int) or not 2<=steps<=1024:
        raise ValueError("Use 2..1024 steps")
    return [tuple((1-t)**3*u+3*t*(1-t)**2*v+3*t*t*(1-t)*w+t**3*z
                  for u,v,w,z in zip(a,b,c,d)) for t in (i/steps for i in range(steps+1))]


def slab(key,x,y,w,h,*,rows=4,cols=5,depth=None,slant=0,accent=(),holes=(),
         cells=None,tones=None,gap=.42,fill=BLUE,highlight=WARM,**attrs):
    """Oblique projection of a tiled sheet with top/right faces. Rows/columns start at 1.
    depth=(dx,dy) in points. slant is the horizontal shear of the top edge.
    Cells map (row,col) to a colour role, tones map to signed tints in [-1,1].
    No data or variances are inferred. Use depth=(0,0) for a single sheet.
    """
    dx,dy=depth if depth is not None else (.16*w,.13*h)
    a=w-dx-abs(slant)
    b=h-dy
    if min(dx,dy,gap)<0 or min(rows,cols)<1 or a<=cols*gap or b<=rows*gap:
        raise ValueError("No space for cell geometry")
    u,v=a/cols,b/rows
    cells=cells or {}
    tones=tones or {}
    acc=set(accent)
    omit=set(holes)
    for i,j in acc|omit|set(cells)|set(tones):
        if not(1<=i<=rows and 1<=j<=cols):
            raise ValueError("Cell out of range")
    def xy(i,j):
        return (max(-slant,0)+slant*(1-i/rows)+j*u,dy+i*v)
    def shift(p):
        return (p[0]+dx,p[1]-dy)
    g=Art(key,x,y,w,h,fill,highlight,**attrs)
    if dy:
        for j in range(cols):
            p,q=xy(0,j),xy(0,j+1)
            g.poly("top"+str(j+1),[p,shift(p),shift(q),q],tone=.51)
            if j and gap:
                g.line("topGap"+str(j),[p,shift(p)],"#FFFFFF",gap*.72)
    if dx:
        for i in range(rows):
            p,q=xy(i,cols),xy(i+1,cols)
            g.poly("side"+str(i+1),[p,q,shift(q),shift(p)],tone=-.25)
            if i and gap:
                g.line("sideGap"+str(i),[p,shift(p)],"#FFFFFF",gap*.72)
    t=.5*gap/v
    s=.5*gap/u
    for i in range(rows):
        for j in range(cols):
            pos=i+1,j+1
            if pos in omit:
                continue
            p=[xy(i+t,j+s),xy(i+t,j+1-s),xy(i+1-t,j+1-s),xy(i+1-t,j+s)]
            g.poly("r%dc%d"%pos,p,cells.get(pos,"@accent" if pos in acc else "@fill"),
                   tone=_n(tones.get(pos,0 if pos in acc or pos in cells else .18)))
    return g.node


def ortho(points,az=-38,el=30):
    """Orthographic projection. z is up. Positive depth is nearer the observer."""
    a,b=radians(az),radians(el)
    result=[]
    for x,y,z in points:
        u=x*cos(a)-y*sin(a)
        v=x*sin(a)+y*cos(a)
        result.append((u,v*sin(b)-z*cos(b),v*cos(b)+z*sin(b)))
    return result


def cloud(key,x,y,w,h,points,*,az=-38,el=30,diameter=None,accent=(),visible=None,
          palette=None,depth_cue=True,extent=None,fill=BLUE,highlight=WARM,**attrs):
    """Project actual xyz rows with stable indices. visible/colour use zero-based
    ORIGINAL indices. Pass identical full points and change only visible to
    show a true subset without moving or rescaling the remaining points.
    extent may be a larger xyz list for a shared frame across variants."""
    projected=ortho(points,az,el)
    bound=projected if extent is None else ortho(extent,az,el)
    if not bound or not projected:
        raise ValueError("Expected xyz points")
    axes=list(zip(*bound))
    dx,dy,dz=(max(q)-min(q) for q in axes)
    mx,my,mz=((max(q)+min(q))/2 for q in axes)
    d=diameter if diameter is not None else max(.52,min(2.2,w*.023))
    if min(w,h)<=d or d<=0:
        raise ValueError("Invalid point diameter")
    scale=min((w-d)/max(dx,1e-8),(h-d)/max(dy,1e-8))
    g=Art(key,x,y,w,h,fill,highlight,**attrs)
    idx=list(range(len(projected))) if visible is None else sorted(set(visible))
    acc=set(accent)
    palette={} if palette is None else palette
    if not idx or len(idx)>8000 or any(i<0 or i>=len(projected) for i in set(idx)|acc):
        raise ValueError("Check point indices or sample the visible subset")
    for i in sorted(idx,key=lambda i:projected[i][2]):
        s,t,z=projected[i]
        shade=.12-.68*(z-mz)/max(dz,1e-8) if depth_cue else 0
        base=palette.get(i) if isinstance(palette,Mapping) else palette[i]
        col=base or ("@accent" if i in acc else "@fill")
        g.dot("p"+str(i),w/2+(s-mx)*scale,h/2+(t-my)*scale,d,col,tone=_n(shade))
    return g.node


def component(n=64,teeth=8):
    """Constructed mechanical coupling for *illustrations only*. No experiment."""
    if n<=0 or n%teeth:
        raise ValueError("Choose n divisible by teeth")
    pts=[]
    for j in range(n):
        theta=j*2*pi/n
        ex=1.0 if (j*teeth/n)%1<.5 else .87
        for r,z in [(ex,-.25),(ex,-.10),(ex,.05),(ex,.2),(.76,.2),(.62,.2),
                    (.52,.2),(.52,.36),(.52,.52),(.4,.52),(.30,.52),(.30,.35)]:
            pts.append((r*cos(theta),r*sin(theta),z))
    return pts


def presets():
    """Small, offline library entries. Only the marks and styles are shipped."""
    P=component(48)
    samples={
        "section":slab("slice",0,0,61,52,rows=6,cols=6,depth=(10,7),gap=.62,
                       accent=[(2,3),(2,4),(3,4)],fill="#5A8BAB"),
        "profile":cloud("part",0,0,80,68,P,diameter=1.56,az=-12,el=33,
                        accent=[i for i,p in enumerate(P) if p[0]>.54 and p[1]<-.12]),
        "shear":slab("plane",0,0,77,47,depth=(0,0),slant=24,rows=5,cols=6,gap=.65,
                     accent=[(3,2),(2,5)],holes=[(4,5),(3,3)],fill="#338678")}
    return {k:{a:b for a,b in n.items() if a not in {"x","y","id","kind"}} for k,n in samples.items()}
def surface(key,x,y,w,h,xyz,faces,*,az=-25,el=38,fill="#699DB5",highlight=WARM,
            palette=None,accent=(),light=(-.4,-.6,.75),shade=None,extent=None,
            stroke="",lw=.31,visible=None,seal=True,**attrs):
    """Project a small polygon mesh into individually editable faces.

    xyz is a sequence of (x,y,z) with z up, faces are planar index tuples
    with consistent outward winding. Face IDs and palette indices start at
    zero. Pass the same extent for aligned views. Palette data disables
    lighting by default, preserving the colour key. Painter ordering uses
    mean depth. For dense geometry / intersecting surfaces use a real
    depth-tested render and an independent editable annotation layer.
    """
    points=[tuple(map(_n,p)) for p in xyz]
    faces=[tuple(f) for f in faces]
    if not points or not faces or min(w,h)<=0:
        raise ValueError("Expected a mesh and positive bounds")
    if any(len(p)!=3 for p in points):
        raise ValueError("Vertex must have three coordinates")
    proj=ortho(points,az,el)
    frame=proj if extent is None else ortho(extent,az,el)
    if not frame:
        raise ValueError("Empty projection frame")
    xs,ys,_=zip(*frame)
    scale=min(w/max(max(xs)-min(xs),1e-8),h/max(max(ys)-min(ys),1e-8))
    ox=w/2-(min(xs)+max(xs))*scale/2
    oy=h/2-(min(ys)+max(ys))*scale/2
    loc=[(ox+px*scale,oy+py*scale) for px,py,_ in proj]
    use=list(range(len(faces))) if visible is None else sorted(set(visible))
    acc=set(accent)
    if not 1<=len(use)<=8000 or any(not isinstance(i,int) or i<0 or i>=len(faces) for i in set(use)|acc):
        raise ValueError("Check face selection or simplify the surface")
    if len(light)!=3 or not sum(a*a for a in light):
        raise ValueError("Expected a non-zero illumination vector")
    if shade is None:shade=palette is None
    ll=sum(a*a for a in light)**.5
    a=Art(key,x,y,w,h,fill,highlight,**attrs)
    def order(i):
        f=faces[i]
        if not 3<=len(f)<=128 or any(not isinstance(j,int) or not 0<=j<len(points) for j in f):
            raise ValueError("Invalid face f%d"%i)
        return sum(proj[j][2] for j in f)/len(f)
    for i in sorted(use,key=order):
        ids=faces[i]
        paths=[loc[j] for j in ids]
        tone=0
        if shade:
            # Newell normal, useful when the first edge is very short.
            normals=[0.,0.,0.]
            for j,k in zip(ids,ids[1:]+ids[:1]):
                p,q=points[j],points[k]
                for dim in range(3):
                    u,v=(dim+1)%3,(dim+2)%3
                    normals[dim]+=(p[u]-q[u])*(p[v]+q[v])
            length=sum(t*t for t in normals)**.5
            if length<1e-10:raise ValueError("Degenerate face f%d"%i)
            dot=sum(l*n for l,n in zip(light,normals))/(ll*length)
            tone=-.32+.72*max(0.,dot)
        col=None if palette is None else palette.get(i) if isinstance(palette,Mapping) else palette[i]
        a.poly("f%d"%i,paths,col or ("@accent" if i in acc else "@fill"),
               tone=_n(tone),stroke=stroke,lw=lw,seal=seal)
    return a.node
def site_cell(u, v, rows, cols):
    """Return a 1-based (row, column) in a registered, uniform grid.

    u and v run from 0 (left/top) to 1 (right/bottom). Points on interior
    boundaries enter the next cell. For pixel x,y use (x+.5)/W, (y+.5)/H.
    This does not perform camera projection, feature mapping or registration.
    """
    if not all(type(n) is int and n > 0 for n in (rows,cols)):
        raise ValueError("Positive integer grid dimensions required")
    if not (0 <= u <= 1 and 0 <= v <= 1):
        raise ValueError("Site outside image")
    return min(rows,1+int(v*rows)),min(cols,1+int(u*cols))


def site_marker(key,pic,u,v,*,diameter=4,**style):
    """A native child marker. The editor exposes its site in percent."""
    if not (pic.get('kind')=='image' and pic.get('id') and min(pic['w'],pic['h'],diameter)>0):
        raise ValueError("Use a named image and a positive diameter")
    site_cell(u,v,1,1)
    opt=dict(alias="Sample site",fill="#C13654",stroke="#FFFFFF",lw=.78)
    opt.update(style)
    return dict(id=key,kind='dot',parent=pic["id"],x=(u-.5)*pic["w"],y=(v-.5)*pic["h"],
                w=diameter,h=diameter,**opt)
