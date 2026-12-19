"""Optional native PowerPoint backend for paper_scene.py. Text, lines, images, freeforms."""
from io import BytesIO
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
from pptx.util import Pt
from paper_scene import family


def rgb(c):
    return RGBColor.from_string(c.lstrip("#").upper())


def flat(obj):
    style = obj._element.find(qn("p:style"))
    if style is not None:
        obj._element.remove(style)


def decorate(obj, a, tip=False):
    flat(obj)
    if a["stroke"]:
        obj.line.color.rgb = rgb(a["stroke"])
        obj.line.width = Pt(a["lw"])
        if a.get("dash"):
            obj.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        if tip:
            end = OxmlElement("a:tailEnd")
            end.set("type","triangle")
            end.set("w","sm")
            end.set("len","med")
            obj._element.spPr.get_or_add_ln().append(end)
    else:
        obj.line.fill.background()
    if hasattr(obj,"fill"):
        if a["fill"]:
            obj.fill.solid()
            obj.fill.fore_color.rgb = rgb(a["fill"])
        else:
            obj.fill.background()


def text(shapes, a):
    l,_,r,_ = a["bounds"]
    size, y = a["size"],a["y"]
    # Give the native editor a little advance-width tolerance without moving the label.
    slack = min(.08*size, l)
    obj = shapes.add_textbox(Pt(l-slack),Pt(y-size*.60),Pt(r-l+2*slack),Pt(1.2*size))
    flat(obj)
    tf = obj.text_frame
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.space_before = p.space_after = Pt(0)
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = a["text"]
    name = family(a["font"])
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = a["bold"]
    run.font.italic = bool(a.get("italic"))
    run.font.color.rgb = rgb(a["color"])
    ea = OxmlElement("a:ea")
    ea.set("typeface", name)
    run._r.get_or_add_rPr().append(ea)
    return obj


def write_slide(scene, file):
    deck = Presentation()
    deck.slide_width,deck.slide_height = Pt(scene.w),Pt(scene.h)
    deck.core_properties.title = scene.title
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    for key,items in scene.groups.items():
        group = slide.shapes.add_group_shape()
        group.name = key
        shapes = group.shapes
        for j,a in enumerate(items):
            kind = a["kind"]
            name = a.get("uid",f"{key} / {j+1} {kind}")
            if kind=="text":
                obj = text(shapes,a)
                name = a.get("uid",key+" / "+a["text"][:80])
            elif kind=="image":
                obj = shapes.add_picture(BytesIO(a["raw"]), *(Pt(a[q]) for q in ("x","y","w","h")))
            elif kind in ("rect","dot"):
                if kind=="dot":
                    r=a["r"]
                    geo = (a["x"]-r, a["y"]-r, 2*r, 2*r)
                    st = MSO_SHAPE.OVAL
                else:
                    geo = (a["x"],a["y"],a["w"],a["h"])
                    st = MSO_SHAPE.RECTANGLE
                obj = shapes.add_shape(st, *(Pt(k) for k in geo))
                decorate(obj,a)
            elif kind=="path":
                pts = [(Pt(x),Pt(y)) for x,y in a["pts"]]
                if not a["fill"] and (len(pts)==2 or a["tip"]):
                    for k,(p,q) in enumerate(zip(pts,pts[1:])):
                        item = shapes.add_connector(MSO_CONNECTOR.STRAIGHT,*p,*q)
                        decorate(item,a,bool(a["tip"]) and k==len(pts)-2)
                        item.name = f"{name} / segment {k+1}"
                    continue
                shape = shapes.build_freeform(*pts[0])
                shape.add_line_segments(pts[1:],close=bool(a["fill"]))
                obj = shape.convert_to_shape()
                decorate(obj,a)
            else:
                raise ValueError(kind)
            obj.name = name
    deck.save(str(file))
