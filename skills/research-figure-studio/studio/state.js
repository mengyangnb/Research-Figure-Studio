"use strict";
const $=s=>document.getElementById(s), q=(s,r=document)=>r.querySelector(s);
const all=(s,r=document)=>Array.from(r.querySelectorAll(s));
const h=x=>esc(String(x??"")).replace(/'/g,"&#39;");
const copy=x=>JSON.parse(JSON.stringify(x)), roundPt=x=>Math.round(x*1000)/1000+0;
const rawInput=$("payload").textContent;
let payload=JSON.parse(rawInput);
let resources=payload.resources,fonts=resources.faces,images=resources.pictures;
let original=payload.doc, marker="__STUDIO_"+"PAYLOAD__";
const shell="<!doctype html>\n"+document.documentElement.outerHTML.replace(rawInput,()=>marker);
const fingerprint=str=>{let n=2166136261; for(let i=0;i<str.length;i++)n=Math.imul(n^str.charCodeAt(i),16777619);return (n>>>0).toString(16)};
let storeId="research-figure:canvas3:"+fingerprint(JSON.stringify(original)+location.pathname);
let D=copy(original), sel=[], part="", prevPart="", mode="select", tab="props", pane="", zoomLevel=1,
    ratio=1,snapLines=true,comparing=false,space=false,drag=null,inlineId="", pendingLink=null, issues=[],
    activeScene, model=new Map(), current=D, hoverId="", markLines=[], preselected=false, undo=[], redo=[],
    matchLast="",matchAt=0,modified=false,saveTimer,toastTimer,restored=false,storageError=false,editingTxn=false;
const ns="http://www.w3.org/2000/svg";
const art=$("art"), guides=$("guides"), stage=$("stage"),paper=$("paper"), props=$("properties");
const kindName={vector:"矢量插图",rect:"矩形模块",dot:"节点",encoder:"编码器",grid:"特征矩阵",image:"原始图片",label:"文字",link:"连接线",path:"路径"};
const kindIcon={vector:"Grid3X3",rect:"RectangleHorizontal",dot:"Circle",encoder:"Box",grid:"Grid3X3",image:"Image",label:"Type",link:"MoveUpRight",path:"Spline"};
const icon=name=>`<svg class="icon" aria-hidden="true" viewBox="0 0 24 24">${GLYPHS[name]||GLYPHS.Circle}</svg>`;
all("[data-icon]").forEach(el=>{el.insertAdjacentHTML("afterbegin",icon(el.dataset.icon));if(el.title&&!el.textContent.trim())el.setAttribute("aria-label",el.title)});
const active=id=>model.get(id), geom=id=>activeScene?.groups?.[id], chosen=()=>active(sel[0]);
const box=id=>geom(id)?.box, center=a=>[(a[0]+a[2])/2,(a[1]+a[3])/2];
function titleOf(n){
 if(!n)return "";
 let a=n.alias||labelValue(n)||labelValue(current.nodes.find(k=>k.parent===n.id&&k.kind==="label"));
 return (a||n.id).replaceAll("*","").replace(/[_^]\{([^}]+)\}/g,"$1").replaceAll("_"," ");
}
function remember(state=JSON.stringify(D),tag="",interval=600){
 const now=Date.now();
 if(!tag || tag!==matchLast || now-matchAt>interval){
   if(undo[undo.length-1]!==state)undo.push(state);
   if(undo.length>80)undo.shift()
 }
 matchLast=tag;matchAt=now;redo=[];modified=true
}
function transaction(fn,tag="",panel=true){
 if(comparing)return;
 const before=JSON.stringify(D);
 try{
   fn();
   if(JSON.stringify(D)===before){if(panel) paint();return}
   remember(before,tag);paint(panel);scheduleSave()
 }catch(error){
   D=JSON.parse(before);paint();toast("未应用修改，请检查对象关系或数值。");console.error(error)
 }
}
function toast(message,delay=2500){
 clearTimeout(toastTimer);$("toast").textContent=message;$("toast").hidden=false;
 toastTimer=setTimeout(()=>$("toast").hidden=true,delay)
}
function showDialog(title,html){
 $("dialog").classList.remove("wide");
 $("dialogTitle").textContent=title;$("dialogBody").innerHTML=html;
 if(!$("dialog").open)$("dialog").showModal()
}
function statusSave(s,ok=true){
 $("saved").innerHTML=icon(ok?"CircleCheck":"Info")+"<span>"+h(s)+"</span>";$("saved").title=s
}
function saveLocal(){
 clearTimeout(saveTimer);
 const additions={};
 for(const d of D.nodes)if(d.kind==="image"&&d.file.startsWith("imported/")&&images[d.file])additions[d.file]=images[d.file];
 try{
   if(JSON.stringify(original)===JSON.stringify(D)){
     localStorage.removeItem(storeId);statusSave("原始版本");return
   }
   localStorage.setItem(storeId,JSON.stringify({doc:D,images:additions}));
   statusSave(livePath?"本次已暂存":"已在本机暂存");storageError=false
 }catch(error){statusSave("请保存编辑版",false);if(!storageError)toast("浏览器无法暂存这次改动，请另存编辑版。",4800);storageError=true}
}
function scheduleSave(){
 statusSave("正在暂存");clearTimeout(saveTimer);saveTimer=setTimeout(saveLocal,280)
}
function timeTravel(forward){
 if(comparing)return;
 lastAiUndo="";
 const from=forward?redo:undo,into=forward?undo:redo;if(!from.length)return;
 const w=D.width,h=D.height;
 into.push(JSON.stringify(D));D=JSON.parse(from.pop());matchLast="";modified=true;
 part="";pendingLink=null;paint();if(D.width!==w||D.height!==h)fit(zoomLevel);scheduleSave()
}
function paperInfo(){
 refreshAssistant();
 const title=$("docname");
 if(document.activeElement!==title)title.value=D.name;
 title.style.width=Math.min(310,Math.max(112,[...title.value].reduce((a,b)=>a+(b.charCodeAt(0)>255?14:8.4),17)))+"px";
 document.title=(D.name||"框架图")+" · 科研绘图";
 $("paperCaption").textContent=comparing?"原始版本":D.name;
 $("paperSize").textContent=(D.width*25.4/72).toFixed(1)+" × "+(D.height*25.4/72).toFixed(1)+" mm";
 $("undo").disabled=!undo.length||comparing;
 $("redo").disabled=!redo.length||comparing;
 $("compare").classList.toggle("on",comparing);
 $("overlayNote").hidden=!comparing;
 $("snap").classList.toggle("on",snapLines);
 all("[data-mode],#save,.exports button,#docname,[data-act=picture]").forEach(b=>b.disabled=comparing);
}
function fit(factor=zoomLevel,pt=null){
 const W=stage.clientWidth,H=stage.clientHeight;
 if(W<1||H<1)return;
 const m=W<560?14:Math.min(44,W*.036);
 const k=Math.min((W-m*2)/current.width,Math.max(80,H-96)/current.height);
 const old=paper.getBoundingClientRect(),rect=stage.getBoundingClientRect();
 const cx=pt?pt[0]:rect.x+W/2, cy=pt?pt[1]:rect.y+H/2;
 const px=(cx-old.x)/Math.max(1,old.width),py=(cy-old.y)/Math.max(1,old.height);
 zoomLevel=Math.max(.4,Math.min(6,factor));ratio=k*zoomLevel;
 const w=current.width*ratio,ht=current.height*ratio;
 paper.style.width=w+"px";paper.style.height=ht+"px";
 $("desk").style.width=Math.max(W,w+2*m)+"px";$("desk").style.height=Math.max(H,ht+94)+"px";
 $("zoom").textContent=Math.round(zoomLevel*100)+"%";
 if(factor===1&&!pt){stage.scrollLeft=0;stage.scrollTop=0}
 else{const next=paper.getBoundingClientRect();stage.scrollLeft+=next.x+px*w-cx;stage.scrollTop+=next.y+py*ht-cy}
 drawSelection();if(inlineId)positionEditor()
}
function rectSVG(b,attributes,pad=0){
 return `<rect x="${b[0]-pad}" y="${b[1]-pad}" width="${Math.max(0,b[2]-b[0]+pad*2)}" height="${Math.max(0,b[3]-b[1]+pad*2)}" ${attributes}/>`
}
function selectedBox(id){
 const g=geom(id);
 if(!g)return null;
 const d=active(id);
 if(part&&sel.length===1&&g.partbox[part])return g.partbox[part];
 if(d.w&&d.h)return [g.x-d.w/2,g.y-d.h/2,g.x+d.w/2,g.y+d.h/2];
 return g.box
}
function corners(b){
 return [[b[0],b[1]],[b[2],b[1]],[b[2],b[3]],[b[0],b[3]]]
}
function handlePoints(id){
 const d=active(id),g=geom(id);
 if(!d||d.locked||part||sel.length!==1)return [];
 if(d.kind==="link"){const a=g.parts[0].pts;return [a[0],a[a.length-1]]}
 return d.w&&d.h?corners(selectedBox(id)):[]
}
function drawSelection(){
 if(!activeScene||comparing||!ratio){guides.innerHTML="";return}
 let txt="",u=1/ratio;
 if(hoverId&&!sel.includes(hoverId)&&geom(hoverId)&&!active(hoverId).hidden)
  txt+=rectSVG(box(hoverId),`fill="#1381760b" stroke="#179086" stroke-width="${.85*u}"`,u);
 let combined=[];
 for(const id of sel){
   const d=active(id);if(!d||d.hidden)continue;
   const b=selectedBox(id),pad=d.kind==="label"?u*2:0;
   const hue=d.locked?"#9d6721":"#05877a";
   if(d.kind==="link"){
      txt+=`<polyline points="${coordtext(geom(id).parts[0].pts)}" fill="none" stroke="#06887860" stroke-width="${4*u}"/>`
   }else{
      txt+=rectSVG(b,`stroke="${hue}" fill="none" stroke-width="${1.45*u}"`,pad);
   }
   combined=merged(combined,b);
   for(const [a,c] of handlePoints(id)){
      txt+=`<rect x="${a-3.5*u}" y="${c-3.5*u}" width="${7*u}" height="${7*u}" rx="${d.kind==="link"?3.5*u:1.2*u}" fill="#fff" stroke="${hue}" stroke-width="${1.4*u}"/>`
   }
 }
 if(sel.length>1&&combined.length)txt+=rectSVG(combined,`stroke="#06796f" fill="none" stroke-dasharray="${3*u} ${3*u}" stroke-width="${u}"`,3*u);
 for(const q of markLines)txt+=`<line x1="${q[0]}" x2="${q[2]}" y1="${q[1]}" y2="${q[3]}" stroke="#b54ca0" stroke-width="${u}" stroke-dasharray="${4*u} ${2*u}"/>`;
 if(drag?.type==="marquee")txt+=rectSVG(drag.rect,`fill="#078e8213" stroke="#0a756a" stroke-width="${u}"`);
 if(pendingLink&&geom(pendingLink)){
   let b=box(pendingLink);txt+=rectSVG(b,`fill="#0c958025" stroke="#078679" stroke-width="${1.4*u}"`,1.6*u);
   if(cursorPt){let [x,y]=center(b);txt+=`<path d="M${x} ${y} L${cursorPt[0]} ${cursorPt[1]}" stroke="#088174" stroke-width="${1.5*u}" stroke-dasharray="${4*u} ${2*u}"/>`}
 }
 if(drag?.type==="linkend"&&drag.pt){
   let start=drag.static;txt+=`<path d="M${start[0]} ${start[1]} L${drag.pt[0]} ${drag.pt[1]}" stroke="#088174" stroke-width="${1.5*u}" stroke-dasharray="${4*u} ${2*u}"/>`;
 }
 guides.innerHTML=txt
}
function review(){
 const note={bounds:"超出画布",glyph:"当前字库缺字",anchor:"连接目标不存在",long:"超过预留文字宽度",empty:"空文字",small:"矩阵格距过大",short:"箭头末段过短",wire:"连线经过文字",hidden:"连线指向隐藏对象",tiny:"有文字小于 6 pt，建议复核印刷效果"};
 const result=layout_review(current,activeScene).map(([id,type,detail])=>{
   const label=type==="touch"?"与「"+titleOf(active(detail))+"」重叠":note[type]+(detail?" · "+detail:"");
   return {id,type,label}
 });
 issues=result;
 const conflicts=comparing?0:paperFindings().filter(x=>x.warning).length;
 $("paperWarnings").hidden=!conflicts;$("paperWarnings").textContent=conflicts||"";
 $("checks").innerHTML=icon(result.length?"TriangleAlert":"CircleCheck")+(result.length?result.length+" 处待查":"版面检查");
 const hints=comparing?0:adviceList().length;
 if(hints)$("checks").innerHTML+=" · "+hints+" 建议";
 $("checks").classList.toggle("warn",!!result.length)
}
const artCache=new Map();
function drawArt(){
 current=comparing?original:D;
 model=new Map(current.nodes.map(n=>[n.id,n]));
 activeScene=render_model(current,fonts);
 const view="0 0 "+current.width+" "+current.height;
 art.setAttribute("viewBox",view);guides.setAttribute("viewBox",view);
 let prior=null;
 for(const d of current.nodes){
   const id=d.id,g=geom(id);
   const sig=JSON.stringify(g.parts)+String(!!d.hidden);
   let cache=artCache.get(id);
   if(!cache||cache.key!==sig){
     const fragment=document.createElementNS(ns,"svg");
     fragment.innerHTML=group_svg(g,fonts,images,true);
     const el=fragment.firstElementChild;
     el.setAttribute("data-node",id); el.setAttribute("id","node-"+id);
     for(const c of el.children)c.setAttribute("id","part-"+c.getAttribute("id"));
     if(d.hidden)el.setAttribute("display","none");
     if(cache)cache.el.replaceWith(el);
     cache={key:sig,el};artCache.set(id,cache)
   }
   let after=prior?prior.nextElementSibling:art.firstElementChild;
   if(after!==cache.el)art.insertBefore(cache.el,after);
   prior=cache.el
 }
 for(const [id,c] of artCache)if(!model.has(id)){c.el.remove();artCache.delete(id)}
}
function paint(panel=true){
 drawArt();
 if(!comparing)sel=sel.filter(k=>active(k));
 if(!comparing&&part&&(!geom(sel[0])||!geom(sel[0]).partbox[part]))part="";
 review();drawSelection();paperInfo();
 if(panel){showProps();showLayers()}
}
function select(ids,sub="",last=""){
 if(comparing)return;
 sel=ids.filter(id=>active(id));part=sub;prevPart=last||sub;tab="props";hoverId="";
 drawSelection();showProps();showLayers();refreshAssistant()
}
function reveal(id){
 if(!active(id)||comparing)return;
 select([id]);
 const b=box(id),r=paper.getBoundingClientRect(),s=stage.getBoundingClientRect(),c=center(b);
 if(r.left+b[0]*ratio<s.left||r.left+b[2]*ratio>s.right)stage.scrollLeft+=r.left+c[0]*ratio-(s.left+s.right)/2;
 if(r.top+b[1]*ratio<s.top||r.top+b[3]*ratio>s.bottom)stage.scrollTop+=r.top+c[1]*ratio-(s.top+s.bottom)/2
}
function openCompare(){
 comparing=!comparing;drag=null;hoverId="";pendingLink=null;paint();fit();
 if(comparing)$("status").textContent="当前为原始版本，切换回来继续编辑";else setTool("select")
}
function showLayers(){
 if($("drawer").hidden)return;
 const s=$("search").value.toLowerCase().trim();
 $("count").textContent=current.nodes.length;
 $("layerlist").innerHTML=current.nodes.slice().reverse().filter(n=>(titleOf(n)+" "+n.id+" "+kindName[n.kind]).toLowerCase().includes(s)).map(n=>{
  return `<div class="layer ${sel.includes(n.id)?"active":""} ${n.hidden?"off":""}"><button data-pick="${h(n.id)}" title="${h(n.id)}">${icon(kindIcon[n.kind])}<span>${h(titleOf(n))}</span></button><button title="${n.hidden?"显示":"隐藏"}" data-visibility="${h(n.id)}">${icon(n.hidden?"EyeOff":"Eye")}</button></div>`
 }).join("")||'<p class="note">没有匹配的对象。</p>'
}
async function loadFaces(){
 if(!window.DecompressionStream||!window.FontFace)return;
 await Promise.all(Object.entries(fonts).map(async([key,face])=>{
    try{
      const bytes=Uint8Array.from(atob(face.file),v=>v.charCodeAt(0));
      const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate"));
      const font=await new FontFace("Studio"+key,await new Response(stream).arrayBuffer(),
       {weight:["1","3"].includes(key.slice(-1))?"700":"400",style:["2","3"].includes(key.slice(-1))?"italic":"normal"}).load();
      document.fonts.add(font)
    }catch(e){console.warn("使用系统字体预览",key)}
 }))
}


function editReport(includePrior=true,baseline=original){
 // Keep only stable IDs and field paths. Never retain old essay text or deleted files.
 const touched=new Map();
 function mark(id,path){if(!touched.has(id))touched.set(id,new Set());touched.get(id).add(path)}
 if(includePrior)for(const [k,v] of Object.entries(payload.authorEdits||{})){
   for(const f of v)mark(k,f)
 }
 function fields(id,a,b,path=""){
    if(a===b||JSON.stringify(a)===JSON.stringify(b))return;
    if([a,b].every(t=>t==null||typeof t==="object"&&!Array.isArray(t))&&(a||b)){
      const keys=new Set([...Object.keys(a||{}),...Object.keys(b||{})]);
      for(const k of keys)fields(id,a?.[k],b?.[k],path?path+"."+k:k);
    }else mark(id,path)
 }
 const {nodes:old,...initial}=baseline,{nodes:now,...updated}=D;
 for(const key of ["journal","editions"]){delete initial[key];delete updated[key]}
 fields("$document",initial,updated);
 const before=new Map(old.map(n=>[n.id,n])),after=new Map(now.map(n=>[n.id,n]));
 for(const [id,n] of after)if(before.has(id))fields(id,before.get(id),n);else mark(id,"$added");
 for(const [id,n] of before)if(!after.has(id))mark(id,"$removed");
 const order=old.map(n=>n.id).filter(id=>after.has(id)),present=now.map(n=>n.id).filter(id=>before.has(id));
 for(const [i,k] of present.entries())if(order[i]!==k)mark(k,"$order");
 return Object.fromEntries([...touched].map(([k,v])=>[k,[...v].sort()]))
}
