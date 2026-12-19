#!/usr/bin/env python3
"""Build an offline, shareable element finder for one Python-rendered preview."""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from string import Template
from element_check import read, details

PAGE=Template(r'''<!doctype html>
<html lang="zh-Hans"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'">
<title>科研图元素定位</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#F3F5F5;color:#122D37;font:14px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}main{width:min(1480px,96vw);margin:auto;padding:21px 0 28px}
header,.tools,.bar,.pair,.row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}header,.bar{justify-content:space-between}header{margin-bottom:14px}
h1{font-size:19px;font-weight:650;letter-spacing:.015em;margin:0}#summary,.dim,small{color:#526D76}small{font-size:12px}
input,select,button{font:inherit;border-radius:6px;border:1px solid #C3CFD1;padding:6px 10px;color:inherit;background:white}
input:focus,select:focus,button:focus-visible{outline:2px solid #218577;outline-offset:2px}button,select{cursor:pointer}
input[type=search]{width:clamp(170px,19vw,350px)}select{max-width:min(300px,75vw)}
button:hover{background:#EEF6F5}button:disabled{color:#718089;cursor:default}
button.sel,#copy{background:#12635C;border-color:#12635C;color:#fff}
#panel{background:white;border:1px solid #D6E0E1;border-radius:10px;overflow:hidden}
#stage{padding:14px;overflow:auto;max-height:68vh}
#drawing{position:relative;width:100%;line-height:0;min-width:640px;transform-origin:top left}
img{width:100%;height:auto}#surface{width:100%;height:100%;position:absolute;inset:0}
#surface .hit{cursor:crosshair}#focus{pointer-events:none;stroke:#BA4327;stroke-width:1.8;vector-effect:non-scaling-stroke;fill:#D2613710}
.hit:hover{fill:#FFCB563F;stroke:#D8761D;stroke-width:1;vector-effect:non-scaling-stroke}
#panel .bar{padding:8px 14px;border-top:1px solid #E2E8EB}.zoom button{padding:2px 10px}
section{display:grid;grid-template-columns:minmax(300px,2fr) minmax(0,3fr);gap:14px;margin-top:14px}
article{background:white;border:1px solid #D6E0E1;border-radius:10px;padding:15px 18px}
.tag{font-size:12px;letter-spacing:.04em;font-weight:600;color:#466770}
h2{font:600 17px/1.55 ui-monospace,Menlo,monospace;overflow-wrap:anywhere;margin:10px 0 5px}
.mono,code,textarea{font:13px/1.55 ui-monospace,Menlo,Consolas,monospace;overflow-wrap:anywhere}
#meta{margin:5px 0 8px}.row button{padding:3px 10px;font-size:13px}
textarea{display:block;width:100%;resize:vertical;min-height:66px;background:#F2F6F7;border:none;color:#134954;padding:11px 13px;margin:10px 0;border-left:3px solid #78A5A4}
#params{margin-top:11px}.pair label{display:inline-flex;align-items:center;gap:6px;font-size:13px}input[type=number]{width:77px;padding:3px 6px}input[type=color]{width:54px;height:31px;padding:3px}
#hint{font-size:13px}.badge{border-radius:4px;background:#EBF3F3;color:#165A57;padding:2px 6px}
#source{word-break:break-word}#lineage{font-size:13px;margin-top:6px;overflow-wrap:anywhere}
@media(max-width:820px){section{grid-template-columns:1fr}main{padding-top:12px}#stage{padding:6px}#summary{font-size:12px}}
</style></head>
<body><main><header><div><h1>科研图元素定位</h1><div id="summary"></div></div>
<div class="tools"><input type="search" id="search" aria-label="搜索图中内容" placeholder="搜索文字、对象名或单元格"><select id="list" aria-label="匹配的元素"></select></div></header>
<div id="panel"><div id="stage"><div id="drawing">
<img id="proof" alt="论文框架图预览" src="data:image/png;base64,$png">
<svg xmlns="http://www.w3.org/2000/svg" id="surface" aria-label="点选元素"></svg>
</div></div><div class="bar"><small>点选图中元素。细小的上下标和格子可放大后再选。</small>
<div class="tools zoom"><button id="minus" aria-label="缩小">−</button><button id="reset">100%</button><button id="plus" aria-label="放大">＋</button></div></div></div>
<section><article><div class="bar"><span class="tag">选中对象</span><div class="row"><button id="part">部件</button><button id="group">整组</button></div></div>
<h2 id="name"></h2><div id="meta" class="dim"></div><code id="source"></code><div id="lineage" class="dim"></div></article>
<article><div class="bar"><span class="tag">Python 局部修改</span><button id="copy">复制代码</button></div>
<div class="pair" style="margin-top:10px"><select id="action" aria-label="修改方式"></select><div id="params" class="pair" style="margin-top:0"></div></div><textarea id="snippet" rows="2" readonly aria-label="修改代码"></textarea>
<div id="hint">在 <code>edits.py</code> 的 <code>adjust(f)</code> 内添加所需行，保留函数缩进。定位页只生成代码，重新运行 <code>draw.py</code> 后更新成图。</div></article></section>
<noscript>请用浏览器打开本地文件并启用 JavaScript，或运行 lib/element_check.py 查询。</noscript></main>
<script id="data" type="application/json">$data</script>
<script>
"use strict";
const byId = id=>document.getElementById(id);
const data=JSON.parse(byId("data").textContent), objects=data.objects, [W,H]=data.canvas_pt;
const fmt=x=>Math.round(x*100)/100;
const ids=[], bits=new Map(), groupNames=Object.keys(objects);
const put=(k,t)=>{byId(k).textContent=t;};
const ns="http://www.w3.org/2000/svg",svg=byId("surface");
function svgNode(kind,props){
  const n=document.createElementNS(ns,kind);
  Object.keys(props).forEach(k=>n.setAttribute(k,props[k]));svg.append(n);return n
}
svg.setAttribute("viewBox", [0,0,W,H].join(" "));
for(const [group,o] of Object.entries(objects)){
  ids.push(group);
  for(const [id,p] of Object.entries(o.parts)){
    ids.push(id);bits.set(id,p);
    let [l,t,r,b]=p.bounds, n;
    if(p.kind==="path"){
      const coords=p.pts.map(q=>q.join(",")).join(" ");
      n=svgNode(p.fill?"polygon":"polyline",{points:coords,stroke:"transparent","stroke-width":Math.max(p.lw,2.4),fill:p.fill?"transparent":"none","pointer-events":p.fill?"all":"stroke"});
    }else n=svgNode("rect",{x:l,y:t,width:r-l,height:b-t,fill:"transparent"});
    n.setAttribute("class","hit");n.dataset.uid=id;
    n.addEventListener("click",()=>select(id,true));
  }
}
const focus=svgNode("rect",{id:"focus",rx:.5});
put("summary",groupNames.length+" 组 · "+bits.size+" 个部件 · 印刷宽度 "+fmt(W*25.4/72)+" mm");
document.title=data.title+" | 科研图元素定位";
let active="",current="",zoom=1;
const groupOf=id=>id.split("--")[0];
const titleOf=id=>id+(objects[id]?.spec.text?"  "+objects[id].spec.text:"");
function populate(query){
  const q=query.toLowerCase().trim(),box=byId("list");box.replaceChildren();
  for(const id of ids){
    if(!q && id.includes("--") && id!==current)continue;
    if(q && ![id,objects[id]?.spec.text,bits.get(id)?.text].join(" ").toLowerCase().includes(q))continue;
    box.add(new Option(titleOf(id),id))
  }
  if(!box.options.length){box.add(new Option("没有匹配项",""));box.disabled=true}
  else box.disabled=false
}
function input(label,type,value,callback){
  const el=document.createElement("input"), wrap=document.createElement("label");
  wrap.append(document.createTextNode(label));el.type=type;el.value=value;el.setAttribute("aria-label",label);
  if(type==="number"){el.step="0.1";el.min="0.1"}
  wrap.append(el);byId("params").append(wrap);el.oninput=callback;return el
}
function suggest(id,g,obj,p,action="style"){
  byId("params").replaceChildren();
  const cmd=(props)=>'f.edit("'+id+'", '+props+')',putCode=t=>{byId("snippet").value=t;put("copy","复制代码")};
  if(action==="label"){
    const change=()=>putCode('f.edit("'+g+'", text='+JSON.stringify(text.value)+')');
    const text=input("整行文字","text",obj.spec.text,change);text.style.width="min(295px,55vw)"; change();return
  }
  if(action==="align"){
    const ref=document.createElement("select"),axis=document.createElement("select");
    ref.setAttribute("aria-label","参考物");axis.setAttribute("aria-label","对齐方向");
    const avoidsCycle=k=>{let tgt=k;const seen=new Set();while(tgt){if(tgt===g||seen.has(tgt))return false;seen.add(tgt);tgt=objects[tgt]?.spec.parent}return true};
    for(const k of groupNames.filter(k=>objects[k].kind!=="link" && avoidsCycle(k)))ref.add(new Option(k,k));
    axis.add(new Option("中心横坐标","x"));axis.add(new Option("中心纵坐标","y"));
    if(obj.spec.parent)ref.value=obj.spec.parent;
    byId("params").append(ref,axis);
    const change=()=>putCode('f.align("'+g+'", "'+ref.value+'", axis="'+axis.value+'")');
    ref.onchange=change;axis.onchange=change;change();return
  }
  if(action==="move"){
    const move=()=>putCode('f.move("'+g+'", dx='+Number(dx.value)+', dy='+Number(dy.value)+')');
    const dx=input("水平位移 pt","number","2",move),dy=input("垂直位移 pt","number","0",move);
    dx.removeAttribute("min");dy.removeAttribute("min");move();return
  }
  if(obj.kind==="link" || obj.kind==="path"){
    const line=bits.get(g+"--line"),run=()=>putCode('f.edit("'+g+'", lw='+Math.max(.1,Number(lineWidth.value))+', stroke="'+stroke.value.toUpperCase()+'")');
    const lineWidth=input("线宽 pt","number",fmt(line.lw+.15),run);
    const stroke=input("线色","color",line.stroke||"#243747",run);run();return
  }
  if(p.kind==="text"){
    const run=()=>putCode(cmd('size='+Math.max(.1,Number(size.value))+', color="'+color.value.toUpperCase()+'"'));
    const size=input("字号 pt","number",fmt(p.size+.3),run);
    const color=input("文字颜色","color",p.color,run);run();return
  }
  if(p.kind==="image"){
    putCode('f.move("'+g+'", dx=2, dy=0)');return
  }
  const key=p.fill?"fill":"stroke";
  const run=()=>putCode(cmd(key+'="'+color.value.toUpperCase()+'"'));
  const color=input(key==="fill"?"填充颜色":"描边颜色","color",p[key],run);
  put("copy","复制代码");run()
}
function select(id,clear=false){
  if(!id)return;
  const g=groupOf(id),obj=objects[g];if(!obj)return;
  current=id;active=bits.has(id)?id:Object.keys(obj.parts)[0];
  if(clear){byId("search").value="";populate("")}
  const p=bits.get(active),part=id!==g;
  let [l,t,r,b]=part?p.bounds:obj.bounds;
  for(const [k,v] of Object.entries({x:l-.55,y:t-.55,width:r-l+1.1,height:b-t+1.1}))focus.setAttribute(k,v);
  byId("part").classList.toggle("sel",part);byId("group").classList.toggle("sel",!part);
  put("name",id);
  put("meta",obj.kind+" · "+fmt(r-l)+" × "+fmt(b-t)+" pt  ·  中心 ("+fmt((l+r)/2)+", "+fmt((t+b)/2)+")");
  put("source",[obj.source,...new Set(obj.edits)].join(" → "));
  const children=groupNames.filter(k=>objects[k].spec.parent===g);
  const wires=groupNames.filter(k=>objects[k].kind==="link" && ["a","b"].some(m=>groupOf(objects[k].spec[m].split(".")[0])===g));
  const rel=[...children,...wires];
  put("lineage",[obj.spec.text||obj.spec.source||"",rel.length?"关联对象 "+rel.join("、"):""].filter(Boolean).join(" · "));
  if(!Array.from(byId("list").options).some(o=>o.value===id))byId("list").add(new Option(titleOf(id),id));
  byId("list").value=id;
  const action=byId("action");action.replaceChildren();
  if((part && p.kind!=="image")||obj.kind==="link")action.add(new Option("部件样式","style"));
  if(obj.kind!=="link"){
    action.add(new Option("整组位移","move"));
    if(obj.kind==="label")action.add(new Option("修改文字","label"));
    if(groupNames.some(k=>k!==g&&objects[k].kind!=="link"))action.add(new Option("对齐到…","align"))
  }
  action.onchange=()=>suggest(id,g,obj,p,action.value);action.onchange();
  if(!clear && (zoom>1 || byId("drawing").scrollWidth>byId("stage").clientWidth))focus.scrollIntoView({block:"nearest",inline:"nearest"})
}
byId("part").onclick=()=>select(active);
byId("group").onclick=()=>{const prior=active;select(groupOf(active));active=prior};
byId("search").oninput=()=>{populate(byId("search").value);if(byId("list").value)select(byId("list").value)};
byId("list").onchange=()=>select(byId("list").value);
function setZoom(value){
  zoom=Math.min(4,Math.max(1,value));byId("drawing").style.width=zoom*100+"%";put("reset",Math.round(zoom*100)+"%");
  byId("minus").disabled=zoom===1;byId("plus").disabled=zoom===4;
  if(zoom>1)focus.scrollIntoView({block:"nearest",inline:"nearest"})
}
byId("plus").onclick=()=>setZoom(zoom+.5);byId("minus").onclick=()=>setZoom(zoom-.5);byId("reset").onclick=()=>setZoom(1);
byId("copy").onclick=async()=>{
  try{await navigator.clipboard.writeText(byId("snippet").value);put("copy","已复制")}
  catch(e){byId("snippet").select();put("copy","已选中代码")}
};
setZoom(1);select(data.initial,true);
</script></body></html>''')


def build(index,out,initial=None):
    index,out=Path(index),Path(out)
    if not index.name.endswith(".elements.json"):
        raise ValueError("Expected NAME.elements.json")
    meta=read(index)
    png=index.with_name(index.name[:-len(".elements.json")]+".png").read_bytes()
    if sha256(png).hexdigest()!=meta.get("preview_sha256"):
        raise ValueError("Preview does not match this object index. Regenerate both.")
    bits=details(meta)
    if not initial:
        initial=next((k for k,v in bits.items() if v["kind"]=="text"),next(iter(bits)))
    if initial not in bits and initial not in meta["objects"]:
        raise ValueError("Unknown initial ID "+initial)
    meta["initial"]=initial
    safe=json.dumps(meta,ensure_ascii=False,separators=(",",":")).replace("&","\\u0026").replace("<","\\u003C").replace(">","\\u003E")
    out.parent.mkdir(exist_ok=True,parents=True)
    with out.open("x",encoding="utf-8") as f:
        f.write(PAGE.substitute(data=safe,png=b64encode(png).decode("ascii")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("index",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--initial",help="Optional group or part ID")
    args=p.parse_args()
    build(args.index,args.out,args.initial)
