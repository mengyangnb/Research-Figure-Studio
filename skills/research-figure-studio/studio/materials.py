"""Local, editable method-figure primitives. No external service, deck or Python dependency.

Example: from materials import place, search, palettes
         nodes.append(place('funnel','trunk',105,60,width=78,fill='#285D82'))
Every part is an ordinary vector mark. Labels, data, and scientific arrows
between nodes are supplied by the paper author. See references/materials.md.
"""
from pathlib import Path
import argparse
import json
import math
import re

from illustrate import Art, bezier

DB=json.loads(Path(__file__).with_name("plates.json").read_text(encoding="utf-8"))
TOPICS=json.loads(Path(__file__).with_name("topics.json").read_text(encoding="utf-8"))
PALETTE_NAMES=("靛蓝与浅紫","酒红与砂黄","土红与杏色","海蓝与米色","靛青与浅粉","墨绿与橄榄","蓝红发散","蓝绿渐变")
INK="#254253"
BLUE="#337FB8"
WATER="#7FB1BC"
CORAL="#D96545"
DARK="#0E427C"
SEA="#487A6D"
F="@fill"
A="@accent"
K="@stroke"
PAPER="#FFFFFF"

def palettes():
    return [{"name":name,"page":53,**row}for name,row in zip(PALETTE_NAMES, DB["palettes"])]

# The same catalogue drives editor search, CLI search, provenance, and documentation.
ITEMS={}
def _add(key,title,group,detail,pages,tags):
    item=DB["groups"].get(key)
    numbers=[item["page"]]if item else [int(k)for k in str(pages).split(",")]
    ITEMS[key]=dict(key=key,title=title,group=group,detail=detail,pages=numbers,tags=tags+" "+" ".join(TOPICS[i-1]["tags"]+" "+TOPICS[i-1]["title"]for i in numbers if i<51),
                    source=item["group"]if item else None)

def _items(category,table):
    for row in table.strip().splitlines():
        k,title,pages,explain,tags=row.strip().split("|")
        _add(k,title,category,explain,pages,tags)

_items("特征与空间","""
funnel|逐级压缩||五级特征体，各面可拆选|encoder 编码 CNN 卷积 compression bottleneck
growth|深度递增||前缘对齐的三段体积|channels 通道 体素 阶梯 tensor
sheets|平行特征面||三张错位平面|feature maps 切片 叠层
bands|并排通道||并排表示不同来源|feature 多模态 RGB geometry slices
channels|五层切片||截面与厚度分开着色|maps channels concat 拼接 CNN
join|双路拼接||相邻通道保留来源色|拼合 concat 多模态 fusion
tiles|斜面格 4 × 4||薄片上的十六个格子|patch tokens 切片 投影 grid
nine|斜面格 3 × 3||九格局部区域|patch tokens 切片 投影 grid
four|斜面格 2 × 2||四格粗尺度|patch tokens 切片 投影 grid
field|局部感受野||五阶网格上的三阶窗口|receptive field 局部卷积 矩阵
kernel|卷积核||九个独立单元|matrix 卷积 九宫格 filter
remap|采样间隔||对应点改变间距|dilation 空洞 卷积 投影
strip|九维向量||顺序与单格可改|embedding 向量 特征条 token
patches|图像块转序列|28,48|行优先的块和序列|ViT visual transformer patch token embedding Vision Permutator
pyramid|多尺度特征塔|32,34|上下层对齐的空间截面|feature pyramid network FPN 金字塔 YOLO
""")
_items("局部运算","""
convolution|局部卷积|1,3,4,5|九格映射到一个输出位置|CNN convolution kernel 感受野 卷积
pool|池化位置|9|四个窗口各保留一格|max pooling 反池化 索引
spread|转置卷积|10|单个输入的覆盖范围|transpose deconv 上采样
dilation|空洞采样|16,31|相同点数，不同间隔|ASPP dilated atrous 感受野 空洞卷积
snake|形变采样|21|规则点与沿轮廓的点|deformable snake 动态蛇形卷积
separable|逐通道滤波|17|每路使用各自的核|depthwise separable convolution 可分离卷积
selective|双核响应|2|不同核宽与汇合|SKNet split fuse select 卷积
weights|通道重标定|7,8,24,25,49|每层对应一个权值|CBAM SGE SE squeeze excitation SENet 通道注意力
circular|循环邻域|50|首尾相接的卷积窗口|global circular convolution 环形
""")
_items("网络结构","""
network|局部图||节点和边分别命名|图结构 邻居 graph GNN
dense|全连接层|11,12,13|分层节点与逐条连线|MLP dropout perceptron FC 神经元
forest|分支树|18|两级二分与叶子|决策树 随机森林 tree
margin|分类间隔|19|两种点形与平行边界|支持向量机 SVM 超平面
skip|跨层相加|22,23,26|短路在加号处汇合|shortcut add residual transformer 残差 ResNet
bridge|对称跳连|14,40|相同尺度横向对应|U-Net UNet encoder decoder attention 上采样 下采样
nested|嵌套跳连|33|同层密集和跨层路线|U-Net++ UNet++ skip segmentation
heads|多尺度输出|34|粗中细三路预测分支|YOLO multi-scale 三头 detection
state|递推与展开|15,20,41|单步反馈对应连续时刻|RNN SSM Mamba LSTM recurrent 递归 状态
bidir|双向时序|42,43|上下两路逆向传递|BiLSTM 长短期记忆 双向序列
series|多滞后取样|38|同一时间轴上取不同片段|LSTNet 时间序列 long short sequence
graphseq|时空依赖|37,39|同一节点在三帧间对应|STGSA MDGCN graph 时空图 时间
""")
_items("注意力与表征","""
windows|窗口平移|27|同一组格子，窗口错位|Swin Transformer shifted window 注意力
headsattn|多头分组|26,30|各头内三组输入，输出再拼接|attention multi-head QKV 注意力 Transformer
restore|摊平与复位|29|局部块的次序保持|location sensing LST transformer flatten restore token
pairing|跨模态对应|45|两列元素成对对齐|text image CLIP contrastive embedding DALL E 配对 对比
teacher|教师与学生|44|数据分流及反向参数更新|EMA DPL teacher student 伪标签 动量
bank|逐帧记忆|47|共享时间轴与选取标记|memory QDMN bank 时序 筛选
noise|逐步扰动|46|同一规则点集逐级扰动|LDM diffusion latent space 扩散 去噪
adversary|鉴别分支|35,36|真实与生成分支共用判别器|GAN BiGAN 对抗 generative
""")
_items("运算符","""
plus|圆加||相加节点|sum 加法 残差 add
cross|圆乘||需在图中定义乘法含义|multiply product 乘法
inner|圆点||按论文定义运算|点乘 门控 dot
""")

def _name(s):
    return re.sub(r"[\s_\-#]+","",str(s).casefold().replace("×","x"))

def search(query=""):
    words=[_name(v)for v in query.split()]
    out=[]
    for spec in ITEMS.values():
        index=_name(" ".join(spec[k]for k in ("key","title","detail","group","tags")))
        if all(int(v)in spec["pages"] if v.isdigit()else v in index for v in words):
            out.append(spec.copy())
    return out

def _box(o,k,x,y,w,h,depth,col=F,line=K,lw=.4,tone=0):
    d=min(depth,w-.1,h-.1)
    a,b=x+w-d,y+d
    kw=dict(stroke=line,lw=lw)
    o.poly(k+"top",[(x,b),(x+d,y),(x+w,y),(a,b)],col,tone=min(.85,.44+tone*.4),**kw)
    o.poly(k+"side",[(a,b),(x+w,y),(x+w,y+h-d),(a,y+h)],col,tone=-.21+tone*.7,**kw)
    o.rect(k+"front",(a+x)*.5,(b+y+h)*.5,w-d,h-d,col,tone=tone,**kw)

def _extract(key):
    src=DB["groups"][key]
    w,h=src["w"],src["h"]
    mark=key in ("cross","plus","inner")
    o=Art(key,w*.5,h*.5,w,h,fill=DARK if mark else BLUE,highlight=CORAL,stroke=INK)
    if key in ("sheets","tiles","nine","four","join","field"):o.node["fill"]=WATER
    if key=="growth":o.node["fill"]="#CB7460"
    if key=="field":o.node["highlight"]=DARK
    if key=="remap":
        # The slide's four perspective rays terminate in empty space. Use two
        # boundary guides and separate the projected windows for print.
        borders=[(1.0,13.1044,26,25.6273),(35,4.5368,39,41.0182)]
        for t,edge in enumerate((0,1)):
            o.line("s%d"%(146+t),[(l+(0 if i else b),y+edge*c) for i,(l,y,b,c)in enumerate(borders)],K,.62)
    for j,q in enumerate(src["items"]):
        k,shape,xform,v="s"+str(q["id"]),q["shape"],q["box"],q["color"]
        x,y,b,c=xform
        if key=="remap":
            if shape=="line":continue
            if q["id"]<136:x=35+(x-24.6746)*39/50.355;b*=39/50.355
            else:x=1+x*26/31.4608;b*=26/31.4608
        if key=="field"and shape=="line":continue
        base=A if v in ("CD0000","CF0009","E3B4B4","EFDDDD")else F
        if shape=="cube":
            if key=="channels":base=[A,"#F0C483",F,WATER,DARK][j]
            if key in ("tiles","nine","four"):base="#D5E3E5"
            _box(o,k,x,y,b,c,q["adjust"]*min(b,c),base,lw=.38,tone=.4 if key in ("join","bands")else 0)
        elif shape=="parallelogram":
            d=min(b,q["adjust"]*min(b,c))
            o.poly(k,[(x+d,y),(x+b,y),(x+b-d,y+c),(x,y+c)],F,stroke=K,lw=.37,tone=.57 if j%2 else .72)
        elif shape=="rect":
            tone=.32 if key in ("sheets","kernel","strip")else 0
            if key=="field":tone=.26 if q["level"]==60000 else .78
            if key=="remap":
                o.rect(k,x+b/2,y+c/2,b,c,base if v else "",stroke="" if v else "#A3B1B7",lw=.46)
            else:o.rect(k,x+b/2,y+c/2,b,c,base,stroke=K,lw=.38,tone=tone)
        elif shape=="ellipse":
            if mark:o.dot(k,x+b*.5,y+c*.5,b,PAPER if not v else K,height=c,stroke=K,lw=.94)
            else:o.dot(k,x+b*.5,y+c*.5,b,"#E7C58A" if v=="E8BC11"else base,height=c,stroke=K,lw=.45)
        else:
            cx,cy=x+b*.5,y+c*.5
            r=math.radians(q["angle"])
            dx,dy=b*(-.5 if q['flipX']else .5),c*(-.5 if q['flipY']else .5)
            tx=math.cos(r)*dx-math.sin(r)*dy
            ty=math.sin(r)*dx+math.cos(r)*dy
            o.line(k,[(cx-tx,cy-ty),(cx+tx,cy+ty)],K,1 if mark else .55)
    return o
class _Plate(Art):
    """Coordinates in printed pt. Prefix, then stable row/column or endpoint IDs."""
    def __init__(self,key,w,h):
        super().__init__(key,w/2,h/2,w,h,fill=BLUE,highlight=CORAL,stroke=INK)
    def arrow(self,k,pts,col=K,lw=.68,tip=3.1,**kw):
        (u,v),(x,y)=pts[-2:]
        d=math.hypot(x-u,y-v)
        tx,ty=tip*(x-u)/d,tip*(y-v)/d
        self.line(k,pts[:-1]+[(x-.69*tx,y-.69*ty)],col,lw,**kw)
        self.poly(k+"Tip",[(x,y),(x-tx-.43*ty,y-ty+.43*tx),(x-tx+.43*ty,y-ty-.43*tx)],col)
    def grid(self,k,x,y,r,c,unit,*,paint=F,tone=.69,highlight=(),gap=.5,tones=None,accent=A):
        for i in range(r):
            for j in range(c):
                t=i*c+j
                v=tones[t]if tones else tone
                self.rect(k+"r%dc%d"%(i+1,j+1),x+(j+.5)*unit,y+(i+.5)*unit,
                          unit-gap,unit-gap,accent if t in highlight else paint,tone=0 if t in highlight else v)
    def addop(self,k,x,y,op="plus"):
        self.dot(k,x,y,8,PAPER,stroke=K,lw=.68)
        if op=="dot":
            self.dot(k+"dot",x,y,2,K)
        else:
            for j in range(2):
                dx,dy=(1.65,1.65*(-1 if j else 1)) if op=="cross"else ((0,2.45)if j else (2.45,0))
                self.line(k+str(j),[(x-dx,y-dy),(x+dx,y+dy)],K,.8)

def _spatial(k):
    if k in ('patches','restore'):
        g=_Plate(k,107,40)
        if k=='patches':
            tones=(.06,.18,.30,.39,.51,.61,.68,.73,.82)
            g.grid("map",1,5,3,3,10,tones=tones,highlight=(4,))
            g.arrow("flatten",[(34,20),(46,20)])
            for j,t in enumerate(tones):
                g.rect("token%d"%(j+1),52+6.25*j,20,5.48,20,A if j==4 else F,tone=0 if j==4 else t)
            g.line("locator",[(16,21),(16,38),(77,38),(77,31)],A,.7,dash=True)
        else:
            g.grid("left",1,8,3,3,8,highlight=(2,3))
            g.arrow("unfold",[(26,20),(34,20)])
            g.grid("list",35.5,18,1,9,4,highlight=(2,3))
            g.arrow("fold",[(73,20),(81,20)])
            g.grid("right",82,8,3,3,8,highlight=(2,3))
        return g
    if k=="pyramid":
        g=_Plate(k,80,71)
        for i,sz in enumerate((65,45,25)):
            cx,cy=40,54-20*i
            g.poly("plane%d"%i,[(cx-sz*.52,cy-12),(cx+sz*.34,cy-12),(cx+sz*.52,cy+12),(cx-sz*.34,cy+12)],
                   F,tone=.81-.22*i,stroke=K,lw=.45)
        g.line("correspond",[(40,14),(40,54)],K,.71,dash=True)
        for i,cy in enumerate([14,34,54]):g.dot("site%d"%i,40,cy,4+i,A,stroke=PAPER,lw=.58)
        return g
    if k in ("convolution","spread"):
        g=_Plate(k,94,49)
        # 6x6 -> 4x4, valid 3x3 with unit stride. A transpose reverses this correspondence.
        g.grid("large",1,1,6,6,7.8,highlight=(7,8,9,13,14,15,19,20,21))
        g.grid("small",61,8.5,4,4,7.8,highlight=(5,))
        for j,y in enumerate((8.8,32.2)):
            g.line("footprint%d"%j,[(32.2,y),(68.8,16.3+7.8*j)],K,.54)
        g.arrow("direction",[(61,45),(49,45)] if k=="spread" else [(49,45),(61,45)])
        return g
    if k=="pool":
        g=_Plate(k,79,42)
        for i in range(4):
            a,b=i%2,i//2
            col=[A,F,SEA,"#6B619A"][i]
            g.grid("window%d"%i,1+a*21,1+b*21,2,2,9.5,paint=col,highlight=(1,2,0,3)[i:i+1],accent=col)
            g.rect("winner%d"%i,57+14*a,14+14*b,13,13,col)
        g.arrow("reduce",[(42,21),(49,21)])
        return g
    if k=="dilation":
        g=_Plate(k,113,39)
        for j in range(3):
            x=1+38*j
            g.grid("scale%d"%j,x,2,7,7,5,tone=.84)
            for i in range(9):
                dx,dy=(i%3-1)*(j+1),(i//3-1)*(j+1)
                g.dot("rate%dsite%d"%(j+1,i),x+17.5+dx*5,19.5+dy*5,3.35,A if i==4 else K)
        return g
    if k=="snake":
        g=_Plate(k,96,42)
        for j in range(2):
            x=1+j*54
            g.grid("frame%d"%j,x,1,7,7,5.7,tone=.84)
            coords=[(x+(a+1.5)*5.7,1+(b+.5)*5.7)for a,b in enumerate((3,3,3,3,3) if not j else (5,4,3,3,2))]
            g.line("spine%d"%j,coords,K,.84)
            for t,(u,v)in enumerate(coords):
                g.dot("frame%dsite%d"%(j,t),u,v,4.3,A if t==2 else F,stroke=K,lw=.5)
        g.arrow("move",[(42,21),(54,21)])
        return g
    if k in ("separable","selective"):
        n=3 if k=="separable"else 2
        g=_Plate(k,78 if n==3 else 91,20*n+2)
        for i in range(n):
            col=[F,A,SEA][i]
            y=11+20*i
            g.grid("source%d"%i,2,y-8,4,4,4,paint=col if n==3 else F,tone=.43,gap=.32)
            g.arrow("toOp%d"%i,[(19,y),(31,y)])
            r=(3 if i==0 else 5)if n==2 else 3
            g.grid("op%d"%i,32,y-8,r,r,16/r,paint=col,tone=.12,gap=.4)
            g.arrow("toMap%d"%i,[(49,y),(60,y)])
            g.grid("out%d"%i,61,y-7,3,3,4.67,paint=col,tone=.33)
            if n==2:g.arrow("sum%d"%i,[(76,y),(85,y),(85,16.4 if not i else 25.6)])
        if n==2:g.addop("merge",85,21)
        return g
    if k=="weights":
        g=_Plate(k,84,52)
        for i,col in enumerate([WATER,F,A]):
            y=1+14*i
            _box(g,"map%d"%i,1,y,30,21,5,col,lw=.41,tone=.32)
            g.line("associate%d"%i,[(31,y+6),(48,y+6)],K,.6)
            g.rect("lane%d"%i,64,y+6,30,8,"#E9F0F4")
            d=[13,22,29][i]
            g.rect("feature%d"%i,49+d/2,y+6,d,8,col)
        return g
    if k=="circular":
        g=_Plate(k,60,60)
        for j in range(12):
            def p(t,r):
                a=math.pi*(t/6-.5)
                return 30+r*math.cos(a),30+r*math.sin(a)
            g.poly("bin%d"%j,[p(t,r) for r,o in [(26,range(5)),(14,range(4,-1,-1))]for t in [j-.455+.91*u/4 for u in o]],
                   A if j in (11,0,1)else F,tone=0 if j in (11,0,1)else .42)
        g.arrow("wrap",[(30+10*math.cos(t*.16-2.7),30+10*math.sin(t*.16-2.7)) for t in range(26)],K,.82,3.1)
        return g
    raise KeyError(k)
def _net(k):
    if k in ("dense","forest"):
        g=_Plate(k,72,50)
        layers=[[(6,8),(6,25),(6,42)],[(36,5),(36,18),(36,32),(36,45)],[(66,16),(66,34)]] if k=="dense" else [
            [(36,6)],[(18,25),(54,25)],[(8,44),(28,44),(44,44),(64,44)]]
        for i in range(2):
            for j,s in enumerate(layers[i]):
                for t,e in enumerate(layers[i+1]):
                    if k=="dense" or t//2==j:
                        g.line("L%dfrom%dto%d"%(i,j,t),[s,e],K if k=="forest" else "#7A939F",.83 if k=="forest"else .55)
        for i,lay in enumerate(layers):
            for j,(x,y)in enumerate(lay):
                g.dot("L%dnode%d"%(i,j),x,y,8,[F,WATER,A][i],stroke=K,lw=.54,tone=.27 if i!=2 else .05)
        return g
    if k=="margin":
        g=_Plate(k,66,54)
        for i,t in enumerate((-6,0,6)):
            g.line("separator%d"%i,[(4,43+t),(62,10+t)],K,1.1 if t==0 else .52,dash=bool(t))
        for j,(x,y) in enumerate([(9,12),(28,10),(8,22),(20,23),(30,5),(17,15),(35,14)]):
            g.dot("positive%d"%j,x,y,4.8,F)
        for j,(x,y)in enumerate([(26,39),(51,34),(58,26),(33,46),(47,40),(46,29),(56,47)]):
            g.poly("negative%d"%j,[(x,y-2.68),(x+2.9,y+2.13),(x-2.9,y+2.13)],A)
        return g
    if k=="skip":
        g=_Plate(k,87,37)
        g.arrow("in",[(1,24),(16,24)])
        g.arrow("skip",[(7,24),(7,5),(70,5),(70,19.7)],A,.9)
        g.dot("split",7,24,2.4,K)
        for i,x in enumerate((17,42)):
            _box(g,"layer%d"%i,x,13,15,21,4,F,tone=.37)
            g.arrow("forward%d"%i,[(x+16,24),(41 if not i else 65.8,24)])
        g.addop("plus",70,24)
        g.arrow("out",[(74.5,24),(86,24)])
        return g
    if k=="bridge":
        g=_Plate(k,115,59)
        xs=[9,32,57,82,105]
        ys=[14,31,48,31,14]
        for i,(x,y) in enumerate(zip(xs,ys)):
            for j in range(2):
                height=[25,20,14,20,25][i]
                g.rect("s%dl%d"%(i,j),x-3.5+j*7,y,5.35,height,F if i<=2 else SEA,tone=.15+.38*j)
            if i<4:
                g.arrow("stage%d"%i,[(x+6.8,y),(x+10.6,y),(x+10.6,ys[i+1]),(xs[i+1]-6.95,ys[i+1])])
            if i<2:g.arrow("skip%d"%i,[(x+7.2,y-7),(xs[4-i]-7,y-7)],A,.86)
        return g
    if k=="nested":
        g=_Plate(k,108,56)
        for i,m in enumerate((5,3,1)):
            for j in range(m):
                x=6+24*i+j*24
                y=7+21*i
                q="level%dstep%d"%(i,j)
                if j+1<m:g.arrow(q+"along",[(x+5,y),(x+19,y)],A,.68)
                if i<2 and j<=m-3:
                    g.arrow(q+"down",[(x+3.8,y+3.3),(x+20.2,y+17.7)],K,.62)
                    g.arrow(q+"up",[(x+27.8,y+17.7),(x+44.2,y+3.3)],SEA,.62)
                g.dot(q,x,y,9.15,F if j==0 else SEA if j==m-1 else A,stroke=K,lw=.56,tone=.4)
        return g
    if k=="heads":
        g=_Plate(k,93,66)
        for j,y in enumerate([9,29,53]):
            a=13+4*j
            _box(g,"level%d"%j,7,y-a/2,22,a,4,F,tone=.2*j)
            if j<2:g.arrow("next%d"%j,[(15,y+a/2+1),(15,[20,42][j])],K,.7,2.4)
            g.arrow("feature%d"%j,[(30,y),(45,y)])
            g.grid("head%d"%j,46,y-5,1,2,10,paint=A,tone=.29)
            g.arrow("read%d"%j,[(67,y),(77,y)])
            g.grid("out%d"%j,78,y-7,2+j,2+j,14/(2+j),paint=SEA,tone=.25)
        return g
    if k=="state":
        g=_Plate(k,114,45)
        for j,x in enumerate([11,50,77,104]):
            g.rect("cell%d"%j,x,23,16,12,F,stroke=K,lw=.54,tone=.54)
            g.arrow("input%d"%j,[(x,43),(x,30)])
            g.arrow("output%d"%j,[(x,16),(x,2)])
            if j in (1,2):g.arrow("step%d"%j,[(x+8.5,23),(x+18.5,23)],A,.92)
        g.arrow("loop",[(19.8,23),(26,23),(26,9),(16,9),(16,16.5)],A,.9)
        for i in (19,25):g.line("equal%d"%i,[(29,i),(38,i)],K,1)
        return g
    if k=="bidir":
        g=_Plate(k,92,42)
        for j in range(4):
            x=9+24.5*j
            for i,y in enumerate([10,32]):
                g.rect("layer%dstep%d"%(i,j),x,y,14,12,F if not i else SEA,stroke=K,tone=.38,lw=.43)
                if j==3:continue
                path=[(x+7.5,y),(x+17,y)]
                g.arrow("way%dstep%d"%(i,j),path[::-1]if i else path,F if not i else SEA,.85)
            g.line("time%d"%j,[(x,16.5),(x,25.5)],"#73878E",.65,dash=True)
        return g
    if k=="series":
        g=_Plate(k,96,43)
        for j,row in enumerate([(0,4,8,12),(5,7,9,11),(9,10,11,12)]):
            g.grid("lag%d"%j,2,2.5+j*14,1,13,6.6,tone=.82,highlight=row)
            g.line("baseline%d"%j,[(2,11+j*14),(92,11+j*14)],K,.38)
        g.line("target",[(92,2),(92,41)],K,.94)
        return g
    if k=="graphseq":
        g=_Plate(k,114,53)
        for j in reversed(range(3)):
            x=2+j*39
            g.poly("time%d"%j,[(x,2),(x+32,14),(x+32,51),(x,39)],F,stroke=K,tone=.79,lw=.43)
            nodes=[(x+8,15),(x+20,26),(x+9,34),(x+25,40)]
            for a,b in [(0,1),(1,3),(1,2)]:g.line("t%de%d%d"%(j,a,b),[nodes[a],nodes[b]],K,.66)
            if j<2:g.arrow("track%d"%j,[(x+23,26),(x+55,26)],A,.86,2.85,dash=True)
            for i,(u,v)in enumerate(nodes):
                g.dot("t%dv%d"%(j,i),u,v,5.75 if i==1 else 4.6,A if i==1 else F,stroke=K,lw=.37)
        return g
    raise KeyError(k)
def _represent(k):
    if k=="windows":
        g=_Plate(k,96,44)
        for i in (0,1):
            x=2+52*i
            for a in range(6):
                for b in range(6):
                    col=(b//3+2*(a//3))
                    g.rect("plane%dr%dc%d"%(i,a+1,b+1),x+3.25+6.5*b,5.25+a*6.5,5.92,5.92,
                           F if col%2 else SEA,tone=.66 if col>1 else .23)
            offset=0 if not i else 6.5
            for j in range(2):
                for t in range(2):
                    u,v=x+j*19.5+offset,2+t*19.5+offset
                    if i and (j==1 or t==1):continue
                    g.rect("frame%dr%dc%d"%(i,t,j),u+9.75,v+9.75,19.5,19.5,"",stroke=K if not i else A,lw=1.28 if i else .55)
        g.arrow("shift",[(42.5,21.5),(52.5,21.5)])
        return g
    if k=="headsattn":
        g=_Plate(k,99,58)
        for j in range(3):
            y=10+j*19
            for t,col in enumerate([F,SEA,A]):
                g.rect("head%dv%d"%(j,t),10,y-5+t*5,17,3.92,col,tone=.08+j*.19)
            g.arrow("mix%d"%j,[(20,y),(31,y)])
            g.grid("head%da"%j,32,y-7.5,3,3,5,tones=(.12,.55,.82,.46,.19,.77,.84,.72,.18))
            g.arrow("attention%d"%j,[(48,y),(61,y)])
            g.rect("response%d"%j,67,y,9,14,F,tone=j*.25)
            g.arrow("merge%d"%j,[(73,y),(80,y),(80,14+j*15),(86,14+j*15)],K,.6,2.4)
            g.rect("row%d"%j,92,14+j*15,9,14,F,tone=j*.25)
        return g
    if k=="pairing":
        g=_Plate(k,70,56)
        for j in range(4):
            y=7.5+13.5*j
            col=A if j==1 else F
            _box(g,"patch%d"%j,2,y-5.5,12,11,2,col,tone=.22)
            g.rect("word%d"%j,58,y,20,7,col,tone=.22)
            g.line("pair%d"%j,[(16,y),(46,y)],col,1 if j==1 else .58)
            g.dot("bind%d"%j,31,y,3.4,PAPER,stroke=col,lw=.8)
        return g
    if k=="teacher":
        g=_Plate(k,94,59)
        g.grid("example",1,22,3,3,5,tone=.48)
        g.line("split",[(17,29.5),(23,29.5)])
        for i,y in enumerate([10,49]):
            g.arrow("feed%d"%i,[(23,29.5),(23,y),(33,y)])
            g.poly("encoder%d"%i,[(34,y-9),(57,y-5),(57,y+5),(34,y+9)],F if i else SEA,stroke=K,tone=.4,lw=.5)
            g.arrow("predict%d"%i,[(58,y),(75,y)])
            g.grid("target%d"%i,76,y-8,4,4,4,paint=F if i else SEA,highlight=(5,6,10)if not i else(5,10))
        g.dot("tap",23,29.5,2.4,K)
        g.arrow("update",[(46,41),(46,18)],A,.84,3.2,dash=True)
        g.line("match",[(84,19),(84,40)],K,.7)
        g.addop("compare",84,29.5,"dot")
        return g
    if k=="bank":
        g=_Plate(k,94,46)
        for i in range(5):
            x=2+i*19
            g.grid("item%d"%i,x,2,3,3,4.7,paint=F if i!=3 else A,tone=.2 if i in (1,3) else .77)
            g.rect("key%d"%i,x+7.05,21,14,5,F if i!=3 else A,tone=.05 if i in (1,3)else .69)
            if i in (1,3):
                g.arrow("select%d"%i,[(x+7,24.5),(x+7,37),(38 if i==1 else 56,37)],K,.68,3.1)
        g.grid("read",39,33,1,2,8,highlight=(1,))
        return g
    if k=="noise":
        g=_Plate(k,117,36)
        # One irregular set of positions, shared point identity throughout.
        from random import Random
        rng=Random(705)
        origins=[((.5+i%5)/5,(.5+i//5)/5)for i in range(25)]
        targets=[]
        for t,u in origins:
            for _ in range(300):
                a,b=rng.random(),rng.random()
                if all(math.hypot(a-x,b-y)>.108 and math.hypot((a+t-x-i)*.5,(b+u-y-j)*.5)>.089
                       for (x,y),(i,j)in zip(targets,origins)):break
            targets.append((a,b))
        for j in range(3):
            x=3+j*42
            g.rect("limit%d"%j,x+13.5,18,31,31,"",stroke=K,lw=.5)
            for i in range(25):
                t=(.5+i%5)/5
                u=(.5+i//5)/5
                a=t*(1-j/2)+j/2*targets[i][0]
                b=u*(1-j/2)+j/2*targets[i][1]
                g.dot("t%dpoint%d"%(j,i),x+27*a,4.5+27*b,2.86,A if i in (8,9,13,14)else F,tone=.14)
            if j<2:g.arrow("noise%d"%j,[(x+30,18),(x+39.5,18)],K,.65,2.7)
        return g
    if k=="adversary":
        g=_Plate(k,109,51)
        g.grid("real",36,3,3,3,5,tone=.34)
        g.grid("latent",1,31,4,1,4.9,paint=SEA,tone=.25)
        g.arrow("sample",[(7,41),(15,41)])
        g.poly("generator",[(16,37),(29,32),(29,50),(16,45)],SEA,stroke=K,tone=.28,lw=.52)
        g.arrow("synthesize",[(30,41),(35,41)],K,.64,2.5)
        g.grid("synthetic",36,33.5,3,3,5,paint=SEA,tone=.32)
        for t,y in enumerate([10.5,41]):
            g.arrow("item%d"%t,[(52,y),(61,y),(61,19+t*13),(71,19+t*13)])
        g.poly("judge",[(72,12),(91,20),(91,31),(72,39)],F,tone=.34,stroke=K,lw=.52)
        g.arrow("read",[(92,25.5),(102,25.5)])
        g.dot("response",105.5,25.5,5.6,A)
        return g
    raise KeyError(k)

def place(name,key,x,y,*,width=None,fill=None,accent=None,stroke=None,**attrs):
    """Create one fresh native vector node at x,y (centre). Keeps the aspect ratio."""
    if not re.fullmatch("[A-Za-z][A-Za-z0-9_-]*",key)or "--"in key:raise ValueError("Invalid ID")
    spec=ITEMS[name]
    if spec["source"]:g=_extract(name)
    elif spec["group"]=="网络结构":g=_net(name)
    elif spec["group"]=="注意力与表征" and name!="restore":g=_represent(name)
    else:g=_spatial(name)
    n=g.node
    if width is None:width=n['w']
    if not (0<width<1e4 and math.isfinite(x) and math.isfinite(y)):raise ValueError("Invalid size or centre")
    n.update(id=key,x=x,y=y,w=width,h=round(n["h"]*width/n["w"],5),
             alias=spec['title'],libraryType=name,materialPages=spec['pages'][:])
    if spec["source"]:n["sourceShape"]=spec["source"]
    for field,value in [('fill',fill),('highlight',accent),('stroke',stroke)]:
        if value is not None:n[field]=value
    n.update(attrs)
    return n

def catalogue():
    return {"items":[dict(spec,node=place(k,"origin",0,0))for k,spec in ITEMS.items()],
            "palettes":palettes()}


def pages(query="",folder=None):
    """Metadata is portable. Page thumbnails, if installed, stay local."""
    if folder is None:
        config=Path.home()/".config"/"research-figure-studio"/"materials.json"
        if config.is_file():
            loc=json.loads(config.read_text(encoding="utf-8"))
            if loc.get("sha256")==DB["sha256"]:folder=Path(loc["folder"])
        if folder is None:
            cache=Path.home()/".local"/"share"/"research-figure-studio"/DB["sha256"]
            if (cache/"预览").is_dir():folder=cache
    words=[_name(w) for w in query.split()]
    found=[]
    for p in TOPICS:
        t=p["page"]
        keys=[a for a,b in ITEMS.items()if t in b["pages"]]
        match=_name(" ".join(keys+[p['title'],p['tags'],p['guide']]))
        if not all(t==int(w)if w.isdigit()else w in match for w in words):continue
        row=dict(p,keys=keys)
        if folder is not None:
            f=Path(folder)/"预览"/("%02d.png"%t)
            if f.is_file():row["preview"]=str(f.resolve())
        found.append(row)
    return found

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("query",nargs="*",help="Name, keyword(s), page number, or category")
    ap.add_argument("--pages",action="store_true",help="Show matching template pages and optional local preview paths")
    ap.add_argument("--folder",type=Path,help="User-provided local gallery folder")
    ap.add_argument("--palette",action="store_true",help="Show all colour sets")
    ap.add_argument("--node",choices=list(ITEMS),help="Print a ready-to-use single node as JSON")
    ap.add_argument("--id",default="sample")
    ap.add_argument("--width",type=float)
    ap.add_argument("--at",nargs=2,type=float,default=(64,48))
    a=ap.parse_args()
    if a.pages:
        for row in pages(" ".join(a.query),a.folder):
            print("%02d %s | %s | %s"%(row['page'],row['title'],row['tags'],", ".join(row["keys"])))
            print("  "+row["guide"])
            if "preview"in row:print("  "+row["preview"])
    elif a.palette:
        for p in palettes():print(p["name"],*p["colors"])
    elif a.node:
        print(json.dumps(place(a.node,a.id,*a.at,width=a.width),ensure_ascii=False,indent=1,allow_nan=False))
    else:
        for b in search(" ".join(a.query)):
            print("%-13s %-9s %s · %s  p.%s"%(b['key'],b['group'],b['title'],b['detail'],",".join(map(str,b["pages"]))))
if __name__=="__main__":main()
