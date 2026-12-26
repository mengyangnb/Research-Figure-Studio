# The source below drives the browser preview as well as the standalone Python exports.
# Plain functions keep the same geometry, text metrics and arrow endpoints in both runtimes.

def num(x):
    a = int(abs(x) * 10000 + 0.50000002)
    s = str(a // 10000)
    if a % 10000:
        s += "." + str(10000 + a % 10000)[1:].rstrip("0")
    if x < 0 and a > 0:
        return "-" + s
    return s


def esc(s):
    return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;")


def ink(book, c):
    if not c:
        return ""
    value=book["colors"].get(c,c)
    if len(value)!=7 or value[0]!="#":
        raise ValueError("Use a color role or #RRGGBB: "+value)
    for ch in value[1:].upper():
        if ch not in "0123456789ABCDEF":
            raise ValueError("Invalid hex color: "+value)
    return value


def getsize(book, value):
    if isinstance(value, str):
        if value!="body" and value not in book["sizes"]:
            raise ValueError("Unknown size role: "+value)
        return book["sizes"].get(value,9)
    return value


def merged(a, b):
    if not a:
        return [b[0],b[1],b[2],b[3]]
    return [min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]


def position(key, axis, specs, memo, trail):
    tag = key+"."+axis
    if tag in memo:
        return memo[tag]
    if key in trail or key not in specs:
        raise ValueError("Check reference or anchor cycle: "+key)
    d = specs[key]
    parent = d.get("parent","")
    delta = d.get(axis,0)
    if axis in d.get("align_to",{}):
        target = d["align_to"][axis]
        parent = target[0]
        delta = target[1]
    val = delta
    if parent:
        val += position(parent, axis, specs, memo, trail+[key])
    memo[tag]=val
    return val


def rich_tokens(text, italic):
    tokens=[]
    start=0
    i=0
    while i<len(text):
        tag="run"
        j=-1
        skip=1
        if text[i]=="*":
            j=text.find("*",i+1)
        elif text[i] in "_^" and text[i:i+2] in ["_{","^{"]:
            j=text.find("}",i+2)
            skip=2
            tag="sub" if text[i]=="_" else "sup"
        if j>i+skip:
            if i>start:
                tokens.append(["run",text[start:i],italic])
            part=text[i+skip:j]
            alpha=True
            for c in part:
                if c.upper()==c.lower():
                    alpha=False
            tokens.append([tag,part,tag=="run" or alpha or italic])
            i=j+1
            start=i
        else:
            i+=1
    if start<len(text):
        tokens.append(["run",text[start:],italic])
    return tokens


def put(g,key,p):
    p["part"]=key
    g["parts"].append(p)
    g["box"]=merged(g["box"],p["box"])
    g["partbox"][key]=merged(g["partbox"].get(key,[]),p["box"])


def label_parts(doc, fonts, g, d, notices):
    size=getsize(doc,d.get("size","body"))
    seq={"run":0,"sub":0,"sup":0}
    label=d.get("text","")
    if d.get("wrapBefore","") and d["wrapBefore"] in label and "\n" not in label:
        i=label.find(d["wrapBefore"])
        if i>0:
            label=label[:i].rstrip()+"\n"+label[i:]
    lines=label.split("\n")
    step=size*d.get("leading",1.22)
    for i in range(len(lines)):
        y=g["y"]+(i-(len(lines)-1)/2)*step
        label_line(doc,fonts,g,d,notices,seq,lines[i],size,y)
    if not g["parts"]:
        notices.append([d["id"],"empty",""])
        g["box"]=[g["x"]-2,g["y"]-4,g["x"]+2,g["y"]+4]


def label_line(doc,fonts,g,d,notices,seq,value,size,baseline):
    pieces=[]
    width=0
    tokens=rich_tokens(value,d.get("italic",False))
    pair_start=0
    previous=False
    for ti in range(len(tokens)):
        token=tokens[ti]
        role=token[0]
        second=previous
        previous=False
        old_width=width
        if second:
            width=pair_start
        elif d.get("stack_scripts",False) and role!="run" and ti+1<len(tokens):
            after=tokens[ti+1][0]
            if after!="run" and after!=role:
                pair_start=width
                previous=True
        seq[role]+=1
        part=role+str(seq[role])
        over=d.get("parts",{}).get(part,{})
        scale=1 if role=="run" else d.get("script_scale",0.78)
        z=getsize(doc,over.get("size",size*scale))
        bold=over.get("bold",d.get("bold",False))
        italic=over.get("italic",token[2])
        slot=(1 if bold else 0)+(2 if italic else 0)
        font=over.get("font",d.get("font",doc["font"]))+str(slot)
        col=ink(doc,over.get("color",d.get("color","#000000")))
        shift=0
        if role=="sub":
            shift=0.22*size
        if role=="sup":
            shift=-0.32*size
        if second or previous:
            shift=.32*size if role=="sub" else -.40*size
        text=over.get("text",token[1])
        line=[]
        for c in text:
            ff=font
            if c not in fonts[ff]["widths"]:
                if "cn" in fonts and c in fonts["cn"]["widths"]:
                    ff="cn"
                elif c in fonts["f00"]["widths"]:
                    ff="f00"
                else:
                    notices.append([d["id"],"glyph",c])
                    c="?"
            advance=fonts[ff]["widths"][c][0]*z/1000
            if not line or line[-1][0]!=ff:
                line.append([ff,"",0])
            line[-1][1]+=c
            line[-1][2]+=advance
        for run in line:
            ff=run[0]
            string=run[1]
            space=fonts[ff]["widths"][" "][0]*z/1000
            trimmed=string.strip(" ")
            leftpad=len(string)-len(string.lstrip(" "))
            if trimmed:
                pieces.append({"part":part,"kind":"text","face":ff,"text":trimmed,
                         "color":col,"bold":bold and ff!="cn","italic":italic and ff!="cn","size":z,
                         "x":width+leftpad*space+over.get("dx",0),
                         "y":baseline+shift+over.get("dy",0),
                         "w":run[2]-(len(string)-len(trimmed))*space})
            width+=run[2]
        if second:
            width=max(width,old_width)
    align=d.get("align","middle")
    base=g["x"]-(0 if align=="start" else width if align=="end" else width/2)
    if d.get("max_w",0)>0 and width>d["max_w"]+.05:
        notices.append([d["id"],"long",num(width)])
    for p in pieces:
        f=fonts[p["face"]]
        p["x"]+=base
        high=f["ascent"]*p["size"]/1000
        low=f["descent"]*p["size"]/1000
        p["base"]=p["y"]+(high+low)/2
        p["box"]=[p["x"],p["base"]-high,p["x"]+p["w"],p["base"]-low]
        put(g,p["part"],p)


def quad(doc,g,d,name,kind,l,t,w,h,fill,stroke,lw):
    ov=d.get("parts",{}).get(name,{})
    x=l+ov.get("dx",0)
    y=t+ov.get("dy",0)
    a=ov.get("w",w)
    b=ov.get("h",h)
    pen=ov.get("lw",lw)
    color=ink(doc,ov.get("stroke",stroke))
    border=pen/2 if color else 0
    p={"kind":kind,"x":x,"y":y,"w":a,"h":b,"fill":ink(doc,ov.get("fill",fill)),
       "stroke":color,"lw":pen,"box":[x-border,y-border,x+a+border,y+b+border]}
    if kind=="encoder":
        v=d.get("taper",.16)*b
        left=0 if d.get("flip",False) else v
        right=v-left
        p["kind"]="path"
        p["pts"]=[[x,y+left],[x+a,y+right],[x+a,y+b-right],[x,y+b-left]]
    put(g,name,p)


def mix(c, tone):
    # Same integer arithmetic in Python and the compiled JS. A positive
    # tone moves toward paper, a negative tone toward black.
    if not c or tone==0:
        return c
    digits="0123456789ABCDEF"
    full=c.upper()
    result="#"
    amount=min(1,abs(tone))
    for i in [1,3,5]:
        old=digits.index(full[i])*16+digits.index(full[i+1])
        v=int(old*(1-amount)+(255 if tone>0 else 0)*amount+.5000001)
        result+=digits[v//16]+digits[v%16]
    return result


def art_ink(doc,d,ref):
    if ref=="@fill":
        return ink(doc,d.get("fill","#507C99"))
    if ref=="@accent":
        return ink(doc,d.get("highlight","#E58B5B"))
    if ref=="@stroke":
        return ink(doc,d.get("stroke",""))
    return ink(doc,ref)


def vector_parts(doc,g,d):
    # A compact local viewBox of named native marks. Each mark is still a
    # separate SVG element, hit target, override and connection port.
    w=d["w"]
    h=d["h"]
    units=d.get("view",[w,h])
    if min(units[0],units[1])<=0:
        raise ValueError("Invalid vector view")
    sx=w/units[0]
    sy=h/units[1]
    shapes=d["marks"]
    if len(shapes)<1 or len(shapes)>8000:
        raise ValueError("Expected 1 to 8000 vector marks")
    seen={}
    for m in shapes:
        key=m["id"]
        if not key or key in seen or "--" in key or "." in key or key in ["frame","shadow","constructor","hasOwnProperty","prototype","__proto__","toString"]:
            raise ValueError("Invalid or reused mark ID")
        for ch in key:
            if ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-":
                raise ValueError("Use ASCII mark IDs")
        seen[key]=True
        ov=d.get("parts",{}).get(key,{})
        x=g["x"]-w/2+ov.get("dx",0)
        y=g["y"]-h/2+ov.get("dy",0)
        kind=m.get("kind","path")
        if kind not in ["rect","dot","path"]:
            raise ValueError("Vector marks require rect, dot or path")
        fill=mix(art_ink(doc,d,m.get("fill","@fill")),m.get("tone",0))
        if "fill" in ov:
            fill=ink(doc,ov["fill"])
        pen=art_ink(doc,d,ov.get("stroke",m.get("stroke","")))
        # Close hairline gaps between coplanar faces, even after recolouring.
        if m.get("seal",False) and not pen and "stroke" not in ov:
            pen=fill
        lw=ov.get("lw",m.get("lw",d.get("lw",.5))*min(sx,sy))
        border=lw/2 if pen else 0
        p={"kind":kind,"fill":fill,"stroke":pen,"lw":lw,"dash":m.get("dash",False)}
        if kind=="path":
            pts=[]
            b=[]
            if len(m["points"])<2:
                raise ValueError("Vector path requires at least two vertices")
            for xy in m["points"]:
                u=x+sx*xy[0]
                v=y+sy*xy[1]
                pts.append([u,v])
                b=merged(b,[u-border,v-border,u+border,v+border])
            p["pts"]=pts
            p["box"]=b
        else:
            a=m["w"]*sx
            b=m["h"]*sy
            if min(a,b)<=0:
                raise ValueError("Vector dot and rectangle sizes must be positive")
            u=x+m["x"]*sx-a/2
            v=y+m["y"]*sy-b/2
            p["x"]=u
            p["y"]=v
            p["w"]=a
            p["h"]=b
            p["box"]=[u-border,v-border,u+a+border,v+b+border]
        put(g,key,p)


def shapes(doc,g,d,notices):
    kind=d["kind"]
    w=d["w"]
    h=d["h"]
    l=g["x"]-w/2
    t=g["y"]-h/2
    if kind=="image":
        put(g,"pixels",{"kind":"image","x":l,"y":t,"w":w,"h":h,"file":d["file"],"box":[l,t,l+w,t+h]})
        return
    fill=d.get("fill","#ffffff")
    stroke=d.get("stroke","")
    lw=d.get("lw",.5)
    if d.get("shadow",""):
        shift=d.get("lift",[1.4,1.6])
        quad(doc,g,d,"shadow","rect" if kind=="grid" else kind,l+shift[0],t+shift[1],w,h,d["shadow"],"",lw)
    if kind!="grid":
        quad(doc,g,d,"body",kind,l,t,w,h,fill,stroke,lw)
        return
    rows=d.get("rows",4)
    cols=d.get("cols",4)
    gap=d.get("gap",.55)
    for i in range(d.get("layers",1)-1,0,-1):
        step=d.get("step",1.7)*i
        quad(doc,g,d,"back"+str(i),"rect",l+step,t-step,w,h,d.get("back",fill),stroke,lw)
    if min(w/cols,h/rows)<=gap:
        gap=min(w/cols,h/rows)*.2
        notices.append([d["id"],"small",""])
    cw=(w-(cols-1)*gap)/cols
    ch=(h-(rows-1)*gap)/rows
    selected=d.get("selected",[])
    for i in range(rows):
        for j in range(cols):
            part="r"+str(i+1)+"c"+str(j+1)
            c=d.get("highlight",fill) if i+1 in selected else fill
            c=d.get("cells",{}).get(part,c)
            quad(doc,g,d,part,"rect",l+j*(cw+gap),t+i*(ch+gap),cw,ch,c,"",.5)
    if stroke:
        quad(doc,g,d,"frame","rect",l,t,w,h,"",stroke,lw)


def anchor(model,groups,expr,gap,delta,notices,linkid):
    halves=expr.split(".")
    if len(halves)!=2 or halves[1] not in ["c","n","s","w","e","nw","ne","sw","se"]:
        raise ValueError("Invalid port: "+expr)
    names=halves[0].split("--")
    key=names[0]
    if key not in groups:
        raise ValueError("Missing endpoint: "+expr)
    d=model[key]
    g=groups[key]
    b=g["box"]
    if len(names)>1:
        sub=names[1]
        if sub in g["partbox"]:
            b=g["partbox"][sub]
        else:
            notices.append([linkid,"anchor",expr])
    elif "w" in d and "h" in d:
        b=[g["x"]-d["w"]/2,g["y"]-d["h"]/2,g["x"]+d["w"]/2,g["y"]+d["h"]/2]
    side=halves[1]
    x=(b[0]+b[2])/2
    y=(b[1]+b[3])/2
    if "w" in side:
        x=b[0]-gap
    if "e" in side:
        x=b[2]+gap
    if "n" in side:
        y=b[1]-gap
    if "s" in side:
        y=b[3]+gap
    return [x+delta[0],y+delta[1]]


def connector(doc,g,d,specs,groups,notices):
    link=d["kind"]=="link"
    pts=[]
    if link:
        pads=d.get("gap",1.2)
        if not isinstance(pads,list):
            pads=[pads,pads]
        ends=[]
        for k in ["a","b"]:
            delta=d.get(k+"_offset",[0,0])
            ends.append(anchor(specs,groups,d[k],pads[len(ends)],delta,notices,d["id"]))
        p=ends[0]
        q=ends[1]
        pts.append(p)
        route=d.get("route","direct")
        u=p[0]
        v=p[1]
        x=q[0]
        y=q[1]
        if route not in ["direct","x","y","hv","vh"]:
            raise ValueError("Invalid link route: "+route)
        if route=="direct":
            pts.extend(d.get("via",[]))
        if abs(u-x)>.00001 and abs(y-v)>.00001:
            if route=="x":
                pts.extend([[(x+u)/2,v],[(x+u)/2,y]])
            if route=="y":
                pts.extend([[u,(y+v)/2],[x,(y+v)/2]])
            if route=="hv":
                pts.append([x,v])
            if route=="vh":
                pts.append([u,y])
        pts.append(q)
    else:
        for point in d["points"]:
            pts.append([point[0]+g["x"],point[1]+g["y"]])
    coords=[]
    for p in pts:
        if not coords or p!=coords[-1]:
            coords.append(p)
    if len(coords)<2:
        notices.append([d["id"],"short",""])
        coords.append([coords[0][0]+.05,coords[0][1]])
    arrow=d.get("arrow",3.4 if link else 0)
    tip=[]
    if arrow>0:
        a=coords[-2]
        b=coords[-1]
        dx=b[0]-a[0]
        dy=b[1]-a[1]
        length=(dx*dx+dy*dy)**.5
        if length<arrow:
            notices.append([d["id"],"short",""])
        scale=min(arrow,length)/max(.000001,length)
        dx*=scale
        dy*=scale
        tip=[b,[b[0]-dx-.4*dy,b[1]-dy+.4*dx],[b[0]-dx+.4*dy,b[1]-dy-.4*dx]]
    box=[]
    lw=d.get("lw",.8)
    for a in coords+tip:
        box=merged(box,[a[0]-lw/2,a[1]-lw/2,a[0]+lw/2,a[1]+lw/2])
    put(g,"line",{"kind":"path","pts":coords,"stroke":ink(doc,d.get("stroke","#243747")),
           "fill":ink(doc,d.get("fill","")),"lw":lw,"tip":tip,"dash":d.get("dash",False),"box":box})


def render_model(doc,fonts):
    specs={}
    groups={}
    memo={}
    notices=[]
    if doc["width"]<=0 or doc["height"]<=0:
        raise ValueError("Canvas dimensions must be positive")
    for d in doc["nodes"]:
        if d["id"] in specs:
            raise ValueError("Duplicate ID: "+d["id"])
        if d["kind"] not in ["rect","dot","grid","image","vector","encoder","link","path","label"]:
            raise ValueError("Unknown object type: "+d["kind"])
        if d["kind"] in ["rect","dot","grid","image","vector","encoder"] and min(d["w"],d["h"])<=0:
            raise ValueError("Nonpositive dimensions: "+d["id"])
        if d["kind"]=="grid" and min(d.get("rows",4),d.get("cols",4))<1:
            raise ValueError("Grid needs rows and columns: "+d["id"])
        specs[d["id"]]=d
    for phase in [0,1]:
        for d in doc["nodes"]:
            key=d["id"]
            kind=d["kind"]
            if (kind=="link" and phase==0) or (kind!="link" and phase==1):
                continue
            g={"id":key,"kind":kind,"parts":[],"partbox":{},"box":[],
               "x":position(key,"x",specs,memo,[]),"y":position(key,"y",specs,memo,[])}
            if kind=="label":
                label_parts(doc,fonts,g,d,notices)
            elif kind=="vector":
                vector_parts(doc,g,d)
            elif kind=="path" or kind=="link":
                connector(doc,g,d,specs,groups,notices)
            else:
                shapes(doc,g,d,notices)
            groups[key]=g
            b=g["box"]
            if min(b[0],b[1])<-.01 or b[2]>doc["width"]+.01 or b[3]>doc["height"]+.01:
                notices.append([key,"bounds",""])
    return {"groups":groups,"notices":notices}


def coordtext(points):
    segments=[]
    for pt in points:
        segments.append(num(pt[0])+","+num(pt[1]))
    return " ".join(segments)


def vector_piece(p,uid,fonts,images,live):
    k=p["kind"]
    tag=' id="'+esc(uid)+'"'
    if k=="text":
        f=fonts[p["face"]]
        family=f["family"]
        if live:
            family="Studio"+p["face"]+", "+family
        return ('<text'+tag+' xml:space="preserve" x="'+num(p["x"])+'" y="'+num(p["base"])+
           '" font-family="'+esc(family)+'" font-style="'+("italic" if p["italic"] else "normal")+
           '" font-size="'+num(p["size"])+'" font-weight="'+("700" if p["bold"] else "400")+
           '" fill="'+esc(p["color"])+'">'+esc(p["text"])+'</text>')
    if k=="image":
        return ('<image'+tag+' x="'+num(p["x"])+'" y="'+num(p["y"])+'" width="'+num(p["w"])+
          '" height="'+num(p["h"])+'" xlink:href="'+esc(images[p["file"]]["uri"])+'"/>')
    fill=p.get("fill","")
    style=' fill="'+esc(fill or "none")+'" stroke="'+esc(p.get("stroke","") or "none")+'" stroke-width="'+num(p["lw"])+'"'
    if p.get("dash",False):
        style+=' stroke-dasharray="3 2"'
    if k=="dot":
        return ('<ellipse'+tag+' cx="'+num(p["x"]+p["w"]/2)+'" cy="'+num(p["y"]+p["h"]/2)+
            '" rx="'+num(p["w"]/2)+'" ry="'+num(p["h"]/2)+'"'+style+'/>')
    if k=="rect":
        return ('<rect'+tag+' x="'+num(p["x"])+'" y="'+num(p["y"])+'" width="'+num(p["w"])+
             '" height="'+num(p["h"])+'"'+style+'/>')
    shape="polygon" if fill else "polyline"
    line='<'+shape+tag+' points="'+coordtext(p["pts"])+'"'+style+'/>'
    if p.get("tip",[]):
        line+='<polygon id="'+esc(uid)+'--tip" points="'+coordtext(p["tip"])+'" fill="'+esc(p["stroke"])+'"/>'
    return line


def group_svg(g,fonts,images,live):
    out=['<g id="'+esc(g["id"])+'">']
    seen={}
    for p in g["parts"]:
        key=p["part"]
        ident=g["id"]+"--"+key
        if key in seen:
            ident+="--fragment"+str(seen[key])
        seen[key]=seen.get(key,0)+1
        out.append(vector_piece(p,ident,fonts,images,live))
    out.append("</g>")
    return "".join(out)


def as_svg(doc,scene,fonts,images):
    w=num(doc["width"])
    h=num(doc["height"])
    output=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="'+w+'pt" height="'+h+'pt" viewBox="0 0 '+w+' '+h+'" stroke-linejoin="round" style="font-kerning:none;font-variant-ligatures:none">']
    output.append('<title>'+esc(doc["title"])+'</title>')
    output.append('<rect width="'+w+'" height="'+h+'" fill="#ffffff"/>')
    for d in doc["nodes"]:
        if not d.get("hidden",False):
            output.append(group_svg(scene["groups"][d["id"]],fonts,images,False))
    output.append("</svg>")
    return "\n".join(output)+"\n"


def pdf_color(c):
    digits="0123456789ABCDEF"
    h=c.upper()
    values=[]
    for i in [1,3,5]:
        values.append(num((digits.find(h[i])*16+digits.find(h[i+1]))/255))
    return " ".join(values)


def pdfref(n):
    return str(n)+" 0 R"


def pdfstream(attrs,data):
    return "<< "+attrs+" /Length "+str(len(data))+" >>\nstream\n"+data+"\nendstream"


def pdfadd(objects,body):
    objects.append(body)
    return pdfref(len(objects))


def pdf_font(objects,f,glyphs):
    font_name="/"+f["post"]
    stream=pdfadd(objects,pdfstream("/Filter /FlateDecode /Length1 "+str(f["bytes"]),unpack(f["file"])))
    bbox=[]
    for v in f["box"]:
        bbox.append(num(v))
    desc=pdfadd(objects,"<< /Type /FontDescriptor /FontName "+font_name+" /Flags 4 /FontBBox ["+" ".join(bbox)+
                "] /ItalicAngle "+num(f["angle"])+" /Ascent "+num(f["ascent"])+" /Descent "+num(f["descent"])+
                " /CapHeight "+num(f["ascent"])+" /StemV 80 /FontFile2 "+stream+" >>")
    widths=[]
    maps=[]
    codes=[]
    for key in glyphs.keys():
        g=glyphs[key]
        widths.append(str(g[1])+" ["+num(g[0])+"]")
        codes.append("<"+g[2]+"> <"+g[3]+">")
    for k in range(0,len(codes),90):
        block=codes[k:k+90]
        maps.append(str(len(block))+" beginbfchar\n"+"\n".join(block)+"\nendbfchar")
    cmap=("/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def\n/CMapName /FigureUnicode def\n/CMapType 2 def\n1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n"+
           "\n".join(maps)+"\nendcmap\nCMapName currentdict /CMap defineresource pop\nend end")
    unicode_ref=pdfadd(objects,pdfstream("",cmap))
    cid=pdfadd(objects,"<< /Type /Font /Subtype /CIDFontType2 /BaseFont "+font_name+
         " /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor "+desc+
         " /CIDToGIDMap /Identity /W ["+" ".join(widths)+"] >>")
    return pdfadd(objects,"<< /Type /Font /Subtype /Type0 /BaseFont "+font_name+
                  " /Encoding /Identity-H /DescendantFonts ["+cid+"] /ToUnicode "+unicode_ref+" >>")


def pdf_image(objects,pic):
    info=("/Type /XObject /Subtype /Image /Width "+str(pic["w"])+" /Height "+str(pic["h"])+
           " /BitsPerComponent 8 /Filter /FlateDecode ")
    transparency=""
    if pic.get("alpha",""):
        ref=pdfadd(objects,pdfstream(info+"/ColorSpace /DeviceGray",unpack(pic["alpha"])))
        transparency=" /SMask "+ref
    return pdfadd(objects,pdfstream(info+"/ColorSpace /DeviceRGB"+transparency,unpack(pic["rgb"])))


def pdf_path(points,h):
    res=[]
    for i in range(len(points)):
        p=points[i]
        res.append(num(p[0])+" "+num(h-p[1])+(" m" if i==0 else " l"))
    return " ".join(res)


def ellipse_path(x,y,w,h):
    u=w/2
    v=h/2
    x+=u
    y+=v
    dx=.55228474983*u
    dy=.55228474983*v
    result=[num(x+u)+" "+num(y)+" m"]
    for a in [[x+u,y+dy,x+dx,y+v,x,y+v],[x-dx,y+v,x-u,y+dy,x-u,y],
              [x-u,y-dy,x-dx,y-v,x,y-v],[x+dx,y-v,x+u,y-dy,x+u,y]]:
        s=[]
        for k in a:
            s.append(num(k))
        result.append(" ".join(s)+" c")
    return " ".join(result)+" h"


def as_pdf(doc,scene,fonts,images):
    h=doc["height"]
    objects=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Kids [3 0 R] /Count 1 >>",""]
    font_order=[]
    glyphs={}
    pic_refs={}
    img_order=[]
    ops=["1 j"]
    for d in doc["nodes"]:
        if d.get("hidden",False):
            continue
        for p in scene["groups"][d["id"]]["parts"]:
            kind=p["kind"]
            if kind=="text":
                fk=p["face"]
                if fk not in font_order:
                    font_order.append(fk)
                    glyphs[fk]={}
                codes=[]
                for c in p["text"]:
                    info=fonts[fk]["widths"][c]
                    gid=info[1]
                    codes.append(gid)
                    glyphs[fk]["g"+gid]=[info[0],info[3],gid,info[2]]
                ops.append("BT /"+fk+" "+num(p["size"])+" Tf "+pdf_color(p["color"])+" rg 1 0 0 1 "+
                           num(p["x"])+" "+num(h-p["base"])+" Tm <"+"".join(codes)+"> Tj ET")
                continue
            if kind=="image":
                file=p["file"]
                if file not in pic_refs:
                    pic_refs[file]="Im"+str(len(img_order))
                    img_order.append(file)
                ops.append("q "+num(p["w"])+" 0 0 "+num(p["h"])+" "+num(p["x"])+" "+num(h-p["y"]-p["h"])+
                           " cm /"+pic_refs[file]+" Do Q")
                continue
            line=p.get("stroke","")
            fill=p.get("fill","")
            if fill:
                ops.append(pdf_color(fill)+" rg")
            if line:
                ops.append(pdf_color(line)+" RG "+num(p["lw"])+" w "+("[3 2] 0 d" if p.get("dash",False) else "[] 0 d"))
            if kind=="rect":
                ops.append(num(p["x"])+" "+num(h-p["y"]-p["h"])+" "+num(p["w"])+" "+num(p["h"])+" re")
            if kind=="dot":
                ops.append(ellipse_path(p["x"],h-p["y"]-p["h"],p["w"],p["h"]))
            if kind=="path":
                ops.append(pdf_path(p["pts"],h)+(" h" if fill else ""))
            ops.append("B" if fill and line else "f" if fill else "S" if line else "n")
            if p.get("tip",[]):
                ops.append(pdf_color(line)+" rg "+pdf_path(p["tip"],h)+" h f")
    commands=pdfadd(objects,pdfstream("","\n".join(ops)))
    font_entries=[]
    picture_entries=[]
    for key in font_order:
        font_entries.append("/"+key+" "+pdf_font(objects,fonts[key],glyphs[key]))
    for file in img_order:
        picture_entries.append("/"+pic_refs[file]+" "+pdf_image(objects,images[file]))
    objects[2]=("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 "+num(doc["width"])+" "+num(h)+
           "] /Resources << /Font << "+" ".join(font_entries)+" >> /XObject << "+" ".join(picture_entries)+
           " >> >> /Contents "+commands+" >>")
    pdf="%PDF-1.7\n%âãÏÓ\n"
    xref=["0000000000 65535 f "]
    for i in range(len(objects)):
        padded="0000000000"+str(len(pdf))
        xref.append(padded[len(padded)-10:]+" 00000 n ")
        pdf+=str(i+1)+" 0 obj\n"+objects[i]+"\nendobj\n"
    offset=len(pdf)
    pdf+="xref\n0 "+str(len(xref))+"\n"+"\n".join(xref)+"\ntrailer\n<< /Size "+str(len(xref))+" /Root 1 0 R >>\nstartxref\n"+str(offset)+"\n%%EOF\n"
    return pdf


def segment_hits_label(a,b,box):
    # Segment versus padded axis-aligned text bounds (parametric clipping).
    lo=0
    hi=1
    for i in range(2):
        v=b[i]-a[i]
        left=box[i]-.16
        right=box[i+2]+.16
        if abs(v)<.000001:
            if a[i]<left or a[i]>right:
                return False
        else:
            s=(left-a[i])/v
            t=(right-a[i])/v
            lo=max(lo,min(s,t))
            hi=min(hi,max(s,t))
            if lo>hi:
                return False
    return True


def layout_review(doc,scene):
    # Identical diagnostics in the desktop editor and stand-alone Python.
    groups=scene["groups"]
    seen={}
    obstacles=[]
    lines=[]
    labels=[]
    results=[]
    for n in doc["nodes"]:
        if n.get("hidden",False):
            continue
        key=n["id"]
        seen[key]=True
        kind=n["kind"]
        if kind=="label":
            labels.append(key)
        if kind in ["label","image"]:
            obstacles.append(key)
        if kind=="link" or (kind=="path" and (n.get("guard",False) or n.get("arrow",0)>0)):
            lines.append(n)
    for notice in scene["notices"]:
        if notice[0] in seen:
            results.append(notice)
    for key in labels:
        g=groups[key]
        b=g["box"]
        for other in obstacles:
            if key==other or (groups[other]["kind"]=="label" and key>other):
                continue
            c=groups[other]["box"]
            if min(b[2],c[2])-max(b[0],c[0])>.11 and min(b[3],c[3])-max(b[1],c[1])>.11:
                results.append([key,"touch",other])
        for n in lines:
            pts=groups[n["id"]]["parts"][0]["pts"]
            for j in range(1,len(pts)):
                if segment_hits_label(pts[j-1],pts[j],b):
                    results.append([key,"wire",n["id"]])
                    break
        for piece in g["parts"]:
            if piece["size"]<6:
                results.append([key,"tiny",""])
                break
    for n in lines:
        if n["kind"]=="link":
            for end in ["a","b"]:
                target=n[end].split(".")[0].split("--")[0]
                if target not in seen:
                    results.append([n["id"],"hidden",target])
                    break
    return results


def crossing_point(a,b,c,d):
    # Strict segment interiors. Touching edges, collinear lines and junctions
    # outside these interiors are not flagged as crossings.
    u=b[0]-a[0]
    v=b[1]-a[1]
    w=d[0]-c[0]
    z=d[1]-c[1]
    det=u*z-v*w
    if abs(det)<.00001:
        return []
    x=c[0]-a[0]
    y=c[1]-a[1]
    f=(x*z-y*w)/det
    t=(x*v-y*u)/det
    if min(f,1-f)*max(abs(u),abs(v))<.18 or min(t,1-t)*max(abs(w),abs(z))<.18:
        return []
    return [a[0]+f*u,a[1]+f*v]


def flow_advice(doc,scene):
    # Advisory only. Run on demand, not on every keystroke. A nonconnecting
    # crossing, sloping arrow or a mathematical intersection may be intended.
    reports=[]
    crossings={}
    prev=[]
    for obj in doc["nodes"]:
        if obj.get("hidden",False):
            continue
        kind=obj["kind"]
        if kind!="link" and (kind!="path" or obj.get("arrow",0)<=0):
            continue
        k=obj["id"]
        path=scene["groups"][k]["parts"][0]["pts"]
        for i in range(1,len(path)):
            a=path[i-1]
            b=path[i]
            dx=abs(b[0]-a[0])
            dy=abs(b[1]-a[1])
            if len(path)==2 and .35<min(dx,dy) and min(dx,dy)<2.6 and max(dx,dy)>=8 and min(dx,dy)/max(dx,dy)<.17:
                reports.append(["tilt",k,"",(a[0]+b[0])*.5,(a[1]+b[1])*.5])
            if len(prev)>=1200 or len(reports)>=160:
                reports.append(["limit",k,"",0,0])
                return reports
            for seg in prev:
                if seg[0]!=k:
                    q=crossing_point(a,b,seg[1],seg[2])
                    if len(q)>0:
                        tag=str(int(q[0]*10+.5))+":"+str(int(q[1]*10+.5))
                        item=["cross",seg[0],k,q[0],q[1]]
                        if tag in crossings:
                            reports[crossings[tag]]=item
                        else:
                            crossings[tag]=len(reports)
                            reports.append(item)
                        if len(reports)>=160:
                            reports.append(["limit",k,"",0,0])
                            return reports
            prev.append([k,a,b])
    return reports
# Advisory layer. A rule compares roles explicitly declared by the author.
# Keep these separate from hard layout errors and changes to scientific values.
def inspector_value(doc,node,key):
    if key=="font":
        return node.get("font",doc["font"])
    if key=="size":
        return getsize(doc,node.get(key,"body"))
    if key=="bold":
        return node.get("bold",False)
    if key=="lw":
        return node.get(key,.8 if node["kind"] in ["link","path"] else .5)
    if key=="color":
        return ink(doc,node.get(key,"#000000")).upper()
    if key=="fill":
        return ink(doc,node.get(key,"#ffffff")).upper()
    return ink(doc,node.get(key,"")).upper()


def inspector_read(doc,scene):
    visible={}
    results=[]
    bounds=[]
    explicit=[]
    refs={}
    captions=[]
    for d in doc["nodes"]:
        if d.get("hidden",False):
            continue
        k=d["id"]
        visible[k]=d
        g=scene["groups"][k]
        if not d.get("frameGroup",False):
            bounds=merged(bounds,g["box"])
        if d["kind"]=="label":
            captions.append(k)
        family=d.get("styleGroup","")
        if family:
            tag=d["kind"]+"_"+family
            if tag not in refs:
                refs[tag]=[]
            refs[tag].append(k)
        if d["kind"]=="link":
            pads=d.get("gap",1.2)
            if not isinstance(pads,list):
                pads=[pads,pads]
            if max(pads[0],pads[1])>max(5,d.get("arrow",3.4)*1.8):
                results.append([k,"gap","","",max(pads[0],pads[1])])
    groups=scene["groups"]
    rules=doc.get("inspection",[])
    sets=[]
    arrangement=doc.get("publication",{}).get("at",0)
    for rule in rules:
        if rule.get("layout",arrangement)==arrangement:
            sets.append(rule)
    for tag in refs:
        ids=refs[tag]
        if len(ids)>1:
            n=visible[ids[0]]
            keys=["fill","stroke","lw","shadow"]
            if n["kind"]=="label":
                keys=["font","size","color","bold"]
            if n["kind"] in ["path","link"]:
                keys=["stroke","lw"]
            sets.append({"ids":ids,"fields":keys})
    for rule in sets:
        ids=rule["ids"]
        if len(ids)<2:
            continue
        ref=ids[0]
        if ref not in visible:
            continue
        for k in ids[1:]:
            if k not in visible:
                results.append([ref,"absent",k,"",0])
                continue
            d=visible[k]
            for field in rule["fields"]:
                if field in ["x","y"]:
                    explicit.append(k+"."+field)
                    delta=groups[ref][field]-groups[k][field]
                    if abs(delta)>.1:
                        results.append([k,"align",ref,field,delta])
                elif field in ["stroke","fill","color","font","size","bold","lw","shadow"]:
                    if inspector_value(doc,d,field)!=inspector_value(doc,visible[ref],field):
                        results.append([k,"style",ref,field,0])
    for k in captions:
        d=visible[k]
        ref=d.get("parent","")
        if ref in visible and k+".x" not in explicit and d.get("align","middle")=="middle" and not d.get("freeLabel",False):
            p=visible[ref]
            if p["kind"] in ["rect","dot","encoder","image","grid","vector"] and not p.get("frameGroup",False):
                delta=groups[ref]["x"]-groups[k]["x"]
                inside_taper=p["kind"]=="encoder" and abs(groups[ref]["y"]-groups[k]["y"])<p["h"]*.45
                if not inside_taper and .28<=abs(delta)<=min(3,p["w"]*.18):
                    results.append([k,"near",ref,"x",delta])
    if len(captions)>5:
        others=[]
        for k in captions:
            if visible[k].get("font",doc["font"])!=doc["font"]:
                others.append(k)
        if len(others)==1:
            results.append([others[0],"face","","font",0])
    if bounds and len(visible)>5:
        for j in range(2):
            length=doc["width"] if j==0 else doc["height"]
            before=bounds[j]
            after=length-bounds[j+2]
            if max(before,after)>.13*length and abs(before-after)>.09*length:
                results.append(["","margin","","x" if j==0 else "y",abs(before-after)])
    return results
def background_level(hexcode):
    # Approximate relative luminance after sRGB transfer, only for known opaque fills.
    digits="0123456789ABCDEF"
    rgb=[]
    for j in [1,3,5]:
        c=(digits.index(hexcode[j].upper())*16+digits.index(hexcode[j+1].upper()))/255
        rgb.append(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
    return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]


def operator_inputs(doc):
    # A declared consumer can need multiple direct inputs. Checking only
    # existing edges misses a wire that was never drawn in the first place.
    children={}
    visible={}
    for n in doc["nodes"]:
        if n.get("hidden",False):
            continue
        visible[n["id"]]=True
        if n["kind"]=="link" and n.get("arrow",3.4)>0:
            dst=n["b"].split(".")[0].split("--")[0]
            src=n["a"].split(".")[0].split("--")[0]
            if dst not in children:
                children[dst]=[]
            if src not in children[dst]:
                children[dst].append(src)
    errors={}
    for rule in doc.get("manuscript",{}).get("checks",[]):
        if "inputs" in rule:
            dest=rule["ids"][0]
            for wanted in rule["inputs"]:
                if wanted not in children.get(dest,[]) or wanted not in visible:
                    if dest not in errors:
                        errors[dest]=[]
                    if wanted not in errors[dest]:
                        errors[dest].append(wanted)
    return errors


def port_review(doc,scene):
    # After moving a unit past its neighbour a wire can be long enough again,
    # yet run backwards into the socket. Test the actual first/last segment.
    # An intentionally inward callout on a containing panel is not a data port.
    results=[]
    nodes={}
    for n in doc["nodes"]:
        nodes[n["id"]]=n
    for n in doc["nodes"]:
        if n["kind"]!="link" or n.get("hidden",False):
            continue
        path=scene["groups"][n["id"]]["parts"][0]["pts"]
        if len(path)<2:
            continue
        for end in ["a","b"]:
            port=n[end].split(".")
            ref=port[0].split("--")[0]
            spec=nodes[ref]
            if spec.get("frameGroup",False) or spec.get("backplate",False) or spec.get("hidden",False):
                continue
            if end=="a":
                dx=path[1][0]-path[0][0]
                dy=path[1][1]-path[0][1]
            else:
                dx=path[-2][0]-path[-1][0]
                dy=path[-2][1]-path[-1][1]
            component=0
            if port[1]=="w":
                component=-dx
            if port[1]=="e":
                component=dx
            if port[1]=="n":
                component=-dy
            if port[1]=="s":
                component=dy
            if component<-.35:
                results.append([n["id"],"inward",ref,end+"."+port[1],-component])
    return results


def inspect_connections(doc,scene):
    # Expensive hints belong in the inspector, not in pointer-move handlers.
    items=port_review(doc,scene)
    solid=[]
    links=[]
    labels=[]
    groups=scene["groups"]
    arriving={}
    shared=[]
    for n in doc["nodes"]:
        if n.get("hidden",False):
            continue
        kind=n["kind"]
        if kind=="link":
            links.append(n)
            if n.get("arrow",3.4)>0:
                # Parts on the same object may have different operators.
                socket=n["b"].split(".")[0]
                if socket not in arriving:
                    arriving[socket]=[]
                arriving[socket].append(n)
        if n.get("sharedJunction",False):
            shared.append(n["id"])
        if kind=="label":
            labels.append(n)
        if kind in ["image","grid","encoder","rect"] and not n.get("frameGroup",False) and not n.get("backplate",False):
            if kind=="rect" and not n.get("fill",""):
                continue
            if min(n["w"],n["h"])<6 or n["w"]*n["h"]>doc["width"]*doc["height"]*.20:
                continue
            g=groups[n["id"]]
            rx=n["w"]*.5
            ry=n["h"]*(.29 if kind=="encoder" else .5)
            box=[g["x"]-rx,g["y"]-ry,g["x"]+rx,g["y"]+ry]
            solid.append([n,box])
    if (len(solid)+len(labels))*(len(links)+len(labels))>350000:
        return [["","large","","",0]]
    for socket in arriving:
        cohort=arriving[socket]
        if len(cohort)<2 or socket.split("--")[0] in shared:
            continue
        seen=[]
        for n in cohort:
            op=n.get("joinOp","")
            for prev in seen:
                other=prev.get("joinOp","")
                if op and other and other!=op:
                    items.append([n["id"],"operator",prev["id"],socket,0])
                    break
                if not (op and other) and n.get("dash",False) and prev.get("dash",False) and n.get("stroke","")!=prev.get("stroke",""):
                    items.append([n["id"],"converge",prev["id"],socket,0])
                    break
            if len(seen)<12:
                seen.append(n)
    for n in links:
        k=n["id"]
        pts=groups[k]["parts"][0]["pts"]
        targets=[n["a"].split(".")[0].split("--")[0],n["b"].split(".")[0].split("--")[0]]
        for pair in solid:
            d=pair[0]
            t=d["id"]
            if t in targets:
                continue
            raw=pair[1]
            bb=[raw[0]+1.25,raw[1]+1.25,raw[2]-1.25,raw[3]-1.25]
            # Skip containers that contain an endpoint. Crossing a separate object is suspicious.
            if segment_hits_label(pts[0],pts[0],bb) or segment_hits_label(pts[-1],pts[-1],bb):
                continue
            for j in range(1,len(pts)):
                if segment_hits_label(pts[j-1],pts[j],bb):
                    items.append([k,"through",t,"",0])
                    break
    direct={}
    for n in links:
        if n.get("arrow",3.4)>0:
            target=n["b"].split(".")[0].split("--")[0]
            source=n["a"].split(".")[0].split("--")[0]
            if target not in direct:
                direct[target]=[]
            if source not in direct[target]:
                direct[target].append(source)
    for n in labels:
        k=n["id"]
        ref=n.get("parent","")
        box=groups[k]["box"]
        words_lower=n.get("text","").lower()
        # Vague comparative labels can hide the baseline, time index or population.
        if not n.get("keepNote",False) and len(words_lower)<65:
            change=False
            for phrase in ["relative growth","rate of change","growth rate","relative increase","if improved","相对变化","增长率","变化率"]:
                if phrase in words_lower:
                    change=True
            if change:
                for hint in ["epoch","batch","relative to","since","from ","t-","t−","baseline","基准","前一","相邻","上轮"]:
                    if hint in words_lower:
                        change=False
                if change:
                    items.append([k,"basis",ref,"",0])
        # A single wire into an explicit product is a cue to ask where the
        # other operand comes from. Only flag when a separate symbol is visible.
        if ref and len(direct.get(ref,[]))==1 and not n.get("symbolic",False):
            rhs=n.get("text","").split("=")[-1]
            if ("·" in rhs or "⊙" in rhs or "×" in rhs or "+" in rhs) and rhs.count("*")>=4:
                matched={}
                covered=[]
                for label in labels:
                    token=label.get("text","").strip()
                    parent=label.get("parent","")
                    if parent and parent!=ref and len(token)==3 and token[0]=="*" and token[2]=="*" and token in rhs and parent in groups:
                        if parent in direct[ref]:
                            covered.append(token)
                        else:
                            cost=abs(groups[parent]["y"]-groups[ref]["y"])+abs(groups[parent]["x"]-groups[ref]["x"])
                            if token not in matched or cost<matched[token][0]:
                                matched[token]=[cost,parent]
                for token in matched:
                    if token not in covered:
                        items.append([k,"operand",matched[token][1],token[1],0])
                        break
        # Interposed sentences can split a group of parallel paths in two.
        words=0
        for word in n.get("text","").split(" "):
            if len(word)>1 and word[0].lower() in "abcdefghijklmnopqrstuvwxyz":
                words+=1
        ypos=groups[k]["y"]
        if words>=5 and not n.get("bold",False) and not n.get("keepNote",False) and (box[2]-box[0])>doc["width"]*.20 and doc["height"]*.18<ypos<doc["height"]*.83:
            above=False
            below=False
            for wire in links:
                path=groups[wire["id"]]["parts"][0]["pts"]
                for j in range(1,len(path)):
                    a=path[j-1]
                    b=path[j]
                    if abs(a[1]-b[1])<1 and max(a[0],b[0])>=box[0] and min(a[0],b[0])<=box[2]:
                        if 0<ypos-a[1]<doc["height"]*.23:
                            above=True
                        if 0<a[1]-ypos<doc["height"]*.23:
                            below=True
                if above and below:
                    items.append([k,"corridor","","",words])
                    break
        if not ref:
            continue
        for pair in solid:
            r=pair[0]
            if ref!=r["id"] or r["kind"] not in ["rect","encoder"]:
                continue
            b=pair[1]
            if b[0]<=box[0] and b[1]<=box[1] and b[2]>=box[2] and b[3]>=box[3]:
                fill=r.get("parts",{}).get("body",{}).get("fill",r.get("fill",""))
                if fill:
                    bg=background_level(ink(doc,fill))
                    for p in groups[k]["parts"]:
                        if p.get("color",""):
                            fg=background_level(p["color"])
                            ratio=(max(bg,fg)+.05)/(min(bg,fg)+.05)
                            if ratio<2.8:
                                items.append([k,"contrast",ref,"",ratio])
                                break
    return items

def reading_box(scene,name):
    # A reading cue may address a single cell or path, without changing any link.
    parts=name.split("--")
    group=scene["groups"].get(parts[0])
    if not group or len(parts)>2:
        return []
    if len(parts)==2:
        return group["partbox"].get(parts[1],[])
    return group["box"]


def witness_fill(scene,name):
    # Resolve actual printed ink, including grid selection, role colors and part overrides.
    # A group containing many marks must specify the exact component to compare.
    ids=name.split("--")
    group=scene["groups"].get(ids[0])
    if not group or len(ids)>2:
        return ""
    key=ids[1] if len(ids)>1 else "body"
    if key=="frame" or key=="shadow":
        return ""
    for p in group["parts"]:
        if p.get("part")==key and p.get("kind") in ["dot","rect","path"]:
            return p.get("fill","").upper()
    return ""


def reading_review(doc,scene,reading):
    # Hints guide inspection at actual size. Reading order is not a causal edge.
    notes=[]
    hidden={}
    for n in doc["nodes"]:
        if n.get("hidden"):
            hidden[n["id"]]=True
    for cue in reading:
        path=cue.get("path",[])
        marks=cue.get("mark",[])
        targets=cue.get("covers",[])
        title=cue["name"]
        complete=True
        question=cue.get("test",{})
        for key in path+marks+targets+question.get("show",[])+question.get("compare",[]):
            if key.split("--")[0] in hidden or not reading_box(scene,key):
                notes.append([title,"missing",key])
                complete=False
        if not complete:
            continue
        first=""
        for mid in cue.get("sameMark",[]):
            color=witness_fill(scene,mid)
            if not color:
                notes.append([title,"noFill",mid])
            elif first and color!=first:
                notes.append([title,"differentInk",mid])
            elif not first:
                first=color
        if marks:
            # Measure where a bracket, line pair or band projects onto its intended rows.
            span=[]
            for key in marks:
                span=merged(span,reading_box(scene,key))
            dim=0 if span[2]-span[0]>=span[3]-span[1] else 1
            for key in targets:
                box=reading_box(scene,key)
                pos=(box[dim]+box[dim+2])*0.5
                if pos<span[dim]-2 or pos>span[dim+2]+2:
                    notes.append([title,"span",key])
                elif min(abs(box[1-dim]-span[3-dim]),abs(span[1-dim]-box[3-dim]))>max(18,(box[3-dim]-box[1-dim])*0.48) and (box[1-dim]>span[3-dim] or span[1-dim]>box[3-dim]):
                    notes.append([title,"far",key])
        last=[]
        prev=""
        for key in path:
            box=reading_box(scene,key)
            pt=[(box[0]+box[2])*0.5,(box[1]+box[3])*0.5]
            if last:
                dx=pt[0]-last[0]
                dy=pt[1]-last[1]
                dist=(dx*dx+dy*dy)**0.5
                if dist>max(doc["width"],doc["height"])*0.55:
                    notes.append([title,"jump",prev+" → "+key])
                if cue.get("forward",False) and max(dx,dy)<max(abs(dx),abs(dy))*0.4 and dist>14:
                    notes.append([title,"back",prev+" → "+key])
            last=pt
            prev=key
    return notes
