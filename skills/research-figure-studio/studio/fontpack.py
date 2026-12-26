"""Prepare document fonts for offline figures. Only subsets for text editing and printing are stored."""
import base64
import hashlib
import os
from io import BytesIO
import logging
from pathlib import Path
import zlib

def windows_fonts():
    if os.name=="nt":
        yield Path(os.environ.get("WINDIR",r"C:\Windows"))/"Fonts"
        if os.getenv("LOCALAPPDATA"):yield Path(os.environ["LOCALAPPDATA"])/"Microsoft/Windows/Fonts"

def candidates():
    d=Path('/System/Library/Fonts/Supplemental')
    for name in ('Times New Roman','Arial','Georgia'):
        yield name,[d/(name+v+'.ttf') for v in ('',' Bold',' Italic',' Bold Italic')]
    for name,prefix in (('Times New Roman','times'),('Arial','arial')):
        for win in windows_fonts():yield name,[win/(prefix+v+'.ttf') for v in ('','bd','i','bi')]
    for name in ('Liberation Serif','Liberation Sans'):
        yield name,[Path('/usr/share/fonts/truetype/liberation2')/(name.replace(' ','')+'-'+v+'.ttf') for v in ('Regular','Bold','Italic','BoldItalic')]
    for name in ('DejaVu Serif','DejaVu Sans'):
        yield name,[Path('/usr/share/fonts/truetype/dejavu')/(name.replace(' ','')+v+'.ttf') for v in ('','-Bold','-Italic','-BoldItalic')]

def chars():
    common=set(range(32,384)) | set(range(0x370,0x400)) | set(range(0x2000,0x2300))
    common.update(map(ord,'ℓψχ√∑∂∫↔⊗πℝℱ∙■●△Δ♀♂✓♣♥'))
    return common

def han_chars():
    out=set(range(0x3000,0x3040)) | set(range(0xff01,0xff61)) | set(range(0x2000,0x2100))
    for h in range(0xb0,0xf8):
        for l in range(0xa1,0xff):
            t=bytes((h,l)).decode('gb2312','ignore')
            if len(t)==1: out.add(ord(t))
    out.update(map(ord,'熵阈矢量池化微调感知跨模态增广扩散卷积特征异常掩码交叉注意力样本低秩双向归一残差嵌入提取几何缺陷校准融合矫正偏移拟合重建映射编码器重采样梯度上下文聚合外观门控拼接全局通道激活反向传播邻域归纳推理损失边界伪标签'))
    return out

def prepare(path, family, coverage):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from reportlab.pdfbase.ttfonts import TTFont as Metrics
    logging.getLogger('fontTools.subset').setLevel(logging.ERROR)
    face=TTFont(str(path),recalcTimestamp=False,fontNumber=0)
    flags=face['OS/2'].fsType
    if flags & (0x0002|0x0100|0x0200) or flags & 4 and not flags & 8 or "glyf" not in face:
        raise ValueError(f"Choose an editable, subsettable TrueType font for {family}")
    if 'fvar' in face:
        raise ValueError("Use a static face instead of a variable font")
    cache=Metrics("Temp",str(path),subfontIndex=0).face
    opts=subset.Options()
    opts.layout_features=[]
    opts.hinting=False
    opts.drop_tables+=['DSIG','FFTM','PCLT','LTSH','VDMX','hdmx','kern']
    sub=subset.Subsetter(options=opts)
    sub.populate(unicodes=coverage.intersection(face.getBestCmap()))
    sub.subset(face)
    buf=BytesIO()
    face.save(buf,reorderTables=True)
    raw=buf.getvalue()
    view=TTFont(BytesIO(raw))
    units=view['head'].unitsPerEm
    def unit(v):
        return int(round(v*1000/units))
    table={}
    for code,name in sorted(view.getBestCmap().items()):
        if 0<code<=65535:
            table[chr(code)]=[view['hmtx'][name][0]*1000/units,"%04X"%view.getGlyphID(name),"%04X"%code,view.getGlyphID(name)]
    post=view['post']
    head=view['head']
    font_name=''.join(ch for ch in view['name'].getDebugName(6) or family if ch.isascii() and (ch.isalnum() or ch=='-'))
    prefix=''.join(chr(65+b%26) for b in hashlib.sha256(raw).digest()[:6])
    value=dict(family=family,post=prefix+'+'+font_name,ascent=cache.ascent,descent=cache.descent,
               angle=post.italicAngle,box=[unit(getattr(head,k)) for k in ('xMin','yMin','xMax','yMax')],
               widths=table,bytes=len(raw),file=base64.b64encode(zlib.compress(raw,9)).decode("ascii"))
    face.close()
    view.close()
    return value

def make_fonts(letters,custom=None,cn=None):
    choices=[]
    faces={}
    needed=chars() | {ord(c) for c in letters if ord(c)<0x2e00}
    options=list((custom or {}).items())+list(candidates())
    for family,files in options:
        if family in choices or len(files)!=4 or not all(Path(f).is_file() for f in files): continue
        if len(choices)==3: break
        code="f"+str(len(choices))
        try:
            prepared={code+str(slot):prepare(f,family,needed) for slot,f in enumerate(files)}
        except Exception as exc:
            if family in (custom or {}):raise
            print("Skipping",family,str(exc))
            continue
        choices.append(family)
        faces.update(prepared)
    if not choices:raise ValueError('No editable TrueType family found. Supply --font-config.')
    if cn is not False:
        choices_cn=[Path(cn)] if cn else [Path('/Library/Fonts/Arial Unicode.ttf')]+[d/n for d in windows_fonts() for n in ('msyh.ttc','simsun.ttc','ARIALUNI.TTF')]
        for f in choices_cn:
            if f.is_file():
                try:
                    from fontTools.ttLib import TTFont
                    with TTFont(f,fontNumber=0) as h: family=h['name'].getDebugName(1)
                    faces['cn']=prepare(f,family,han_chars()|set(map(ord,letters)))
                    break
                except Exception as exc:
                    if cn: raise
                    print("Chinese fallback unavailable:",exc)
    return {"families":choices,"faces":faces}
