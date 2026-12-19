#!/usr/bin/env python3
"""可编辑局部运算示例。读取原生模板部件，根据输入计算标签和出图位置。
python3 examples/window/draw.py --row 3 --col 1 --out output/R3C1
row 与 col 为输出图中的坐标，均从 1 开始。默认读取本仓库的 Skill。
"""
import argparse, json, sys, subprocess
from pathlib import Path
# 演示用自定义数据。修改这两处即可重算整张图。3×3 核按互相关定义，不翻转。
X = [[0,0,1,1,2],
     [0,1,1,2,2],
     [0,0,1,3,3],
     [0,0,2,3,3],
     [0,1,2,2,3]]
K = [[-1,0,1],[-2,0,2],[-1,0,1]]
def calculate(r,c):
    assert 1<=r<=3 and 1<=c<=3 and len(X)==5 and all(len(q)==5 for q in X)
    assert len(K)==3 and all(len(q)==3 for q in K)
    assert all(isinstance(n,int) for row in (X+K)for n in row),"使用整数输入"
    Y=[[sum(X[i+a][j+b]*K[a][b]for a in range(3)for b in range(3))for j in range(3)]for i in range(3)]
    patch=[p[c-1:c+2]for p in X[r-1:r+2]]
    parts=[sum(a*b for a,b in zip(row,weight))for row,weight in zip(patch,K)]
    i=3*(r-1)+c
    flat=[n for row in Y for n in row]
    assert sum(parts)==Y[r-1][c-1]==flat[i-1]
    return patch,parts,Y,flat,i
def core(r,c,studio):
    sys.path.insert(0,str(studio))
    from materials import place,palettes
    nodes=[]
    def push(key,kind,x,y,**p):
        n=dict(id=key,kind=kind,x=x,y=y,**p);nodes.append(n);return n
    def text(key,x,y,t,sz=9.5,bold=False,**p):
        return push(key,"label",x,y,text=t,size=sz,bold=bold,color="#101719",**p)
    def wire(name,a,b,**p):
        push(name,"link",0,0,a=a,b=b,lw=.82,arrow=3.7,gap=2.7,stroke="#233644",**p)
    # 第 53 页的海蓝与米色、蓝红发散。颜色指示取样位置与数据性质。
    stroke,blue,ice,cream,sand=palettes()[3]["colors"]
    neg,_,_,light,zero,pos,_,hot,_=palettes()[6]["colors"]
    patch,terms,Y,flat,index=calculate(r,c)
    value=flat[index-1]
    controls={}
    def grid(key,geom,x,y,w,values,fill_fn,size):
        # 从原组合自身的坐标确定读序，避免按幻灯片形状编号误排数据。
        obj=place(geom,key,x,y,width=w,stroke=stroke,alias=key)
        nodes.append(obj);controls[key]=obj
        a=len(values);b=len(values[0]);vw,vh=obj["view"]
        marks=sorted(obj['marks'],key=lambda m:(round(m['y']/vh*a-.5),m['x']))
        assert a*b==len(marks)
        for num,m in enumerate(marks):
            i,j=divmod(num,b);v=values[i][j]
            f,bold=fill_fn(i+1,j+1,v)
            m.update(fill=f,tone=0,lw=.34,stroke=stroke)
            dx=w*(m['x']/vw-.5);dy=obj['h']*(m['y']/vh-.5)
            text(key+'R%dC%d'%(i+1,j+1),dx,dy,str(v).replace('-','−'),size,bold,parent=key)
        return obj
    # 按论文印刷宽度排版。窗口和标签绑定输入，移动整块时引线会一起跟随。
    y=65
    dim=76
    grid("input","field",43,y,dim,X,lambda i,j,v:((ice,False)if r<=i<r+3 and c<=j<c+3 else ("#FFFFFF",False)),9.45)
    push("window","rect",(c-2)*dim/5,(r-2)*dim/5,w=3*dim/5,h=3*dim/5,parent='input',fill='',stroke=neg,lw=1.2)
    grid("patch","kernel",135,y,54,patch,lambda i,j,v:(ice,False),10.3)
    for a,off in [('north',-1),('south',1)]:
        push("expand"+a,"link",0,0,a='input.e',b='patch.w',a_offset=[0,(r-2)*dim/5+off*dim*.3],
             b_offset=[0,off*27],gap=0,arrow=0,stroke="#577E91",lw=.55,dash=True)
    nodes.append(place("inner","dot",178,y,width=11,stroke="#243B47"))
    grid("filter","kernel",221,y,54,K,lambda i,j,v:(pos if v>0 else (light if v<0 else zero),v!=0),10)
    grid("response","kernel",304,y,54,Y,lambda i,j,v:((cream,False)if (i,j)!=(r,c)else("#EEAA79",True)),10.1)
    push("cell","rect",(c-2)*18,(r-2)*18,w=18,h=18,parent="response",fill="",stroke=hot,lw=1.05)
    wire("apply","filter.e","response.w")
    grid("sequence","strip",426,y,129,[flat],lambda i,j,v:((cream,False) if j!=index else("#EEAA79",True)),9.2)
    wire("flatten","response.e","sequence.w")
    mark=sorted(controls["sequence"]["marks"],key=lambda m:m["x"])[index-1]
    off=controls["sequence"]["w"]*(mark["x"]/controls["sequence"]["view"][0]-.5)
    push("token","rect",off,0,w=14,h=28.3,parent="sequence",fill="",stroke=hot,lw=1.05)
    for t,x,lab in [("one",43,"Input  *X*"),("two",178,"Patch–kernel inner product"),("three",304,"Response  *Y*"),("four",426,"Row-major sequence  *v*")]:
        text("section"+t,x,9,lab,11.6,True)
    text("label1",0,48,"Stride 1, no padding",8.9,parent="input")
    text("patchIndex",0,-36,"*P*_{%d,%d}"%(r,c),10.6,parent="patch")
    text("kernelName",0,-36,"*K*",10.6,parent="filter")
    text("sum",178,113," + ".join("("+str(v).replace("-","−")+")" if v<0 else str(v) for v in terms)+"  =  "+str(value).replace("-","−"),10.4)
    text("subsum",178,100,"Sum over the three rows",8.6)
    text("out",0,48,"*Y*_{%d,%d} = %s"%(r,c,str(value).replace("-","−")),10.5,True,parent="response")
    text("locate",0,-27,"*k* = 3(*r* − 1) + *c*",10.1,parent="sequence")
    text("index",0,48,"*v*_{%d} = %s"%(index,str(value).replace("-","−")),10.5,True,parent="sequence")
    push("point","path",off,23,parent="sequence",points=[[-2.5,0],[0,-4.7],[2.5,0]],fill=hot,stroke=hot,lw=.2)
    doc=dict(width=175*72/25.4,height=126,font="f0",name="Window-R%d-C%d"%(r,c),title="From one receptive field to a sequence",colors={},sizes={},nodes=nodes)
    record=dict(input=X,kernel=K,window=patch,row_sums=terms,output=Y,vector=flat,coordinate=[r,c],index=index)
    return doc,record
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for q in ("row","col"):p.add_argument("--"+q,type=int,default=2,choices=(1,2,3))
    p.add_argument("--out",type=Path,required=True,help="新的输出目录")
    p.add_argument("--skill",type=Path,default=Path(__file__).resolve().parents[2]/"skills"/"research-figure-studio")
    a=p.parse_args()
    st=a.skill.resolve()/"studio"
    doc,data=core(a.row,a.col,st)
    a.out.mkdir(exist_ok=False,parents=True)
    for f,t in [('scene',doc),('values',data),('fonts',dict(chinese=False))]:
        (a.out/(f+'.json')).write_text(json.dumps(t,ensure_ascii=False,indent=2),encoding='utf-8')
    subprocess.run([sys.executable,str(st/"build.py"),str(a.out/"scene.json"),
        "--select","filter","--out",str(a.out/"Figure.html"),"--strict-layout","--proof",
        "--font-config",str(a.out/"fonts.json")],check=True)
    print(data)
