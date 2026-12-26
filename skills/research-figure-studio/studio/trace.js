// Read visible, attached arrows only. A reading cue, an adjacent icon and a
// shared color are insufficient evidence of a computational dependency.
function traceGraph(doc){
 const nodes=new Map(doc.nodes.filter(n=>!n.hidden).map(n=>[n.id,n]));
 const before=new Map(),after=new Map(),segments=new Map();
 const add=(map,key,val)=>{if(!map.has(key))map.set(key,[]);map.get(key).push(val)};
 for(const n of nodes.values())if(n.kind==="link"){
   const a=owner(n.a),b=owner(n.b);
   if(!nodes.has(a)||!nodes.has(b))continue;
   const edge={id:n.id,a,b,from:n.a.split(".")[0],to:n.b.split(".")[0]};
   if(!(Number(n.arrow??3.4)>0)){
     add(segments,a,edge);if(a!==b)add(segments,b,edge);
   }else{add(before,b,edge);add(after,a,edge)}
 }
 function resolve(k){
   const n=nodes.get(k);if(!n)return null;
   if(n.kind==="link")return nodes.has(owner(n.b))?owner(n.b):null;
   let id=k;const seen=new Set();
   while(!before.has(id)&&!after.has(id)&&!segments.has(id)&&!seen.has(id)){
     seen.add(id);
     const p=nodes.get(nodes.get(id)?.parent);
     if(!p||p.frameGroup)break;
     id=p.id
   }
   return id
 }
 function walk(id,dir,deep){
   const map=dir==="in"?before:after,key=dir==="in"?"a":"b";
   const keys=new Set([id]),wires=new Set(),pins=new Set(),queue=[id];
   for(let i=0;i<queue.length;i++){
     for(const r of map.get(queue[i])||[]){
       wires.add(r.id);
       for(const name of [r.from,r.to])if(name.includes("--"))pins.add(name);
       if(!keys.has(r[key])){
         keys.add(r[key]);if(deep)queue.push(r[key])
       }
     }
   }
   return {keys,wires,pins}
 }
 return {nodes,before,after,segments,resolve,walk}
}
function traceButton(n){
 if(!n||n.hidden||comparing)return "";
 const g=traceGraph(current),key=g.resolve(n.id);
 if(!key||!(g.before.has(key)||g.after.has(key)||g.segments.has(key)||D.manuscript?.checks?.some(r=>r.inputs&&r.ids.includes(key))))return "";
 return '<div class="traceLaunch">'+elbutton("trace","ArrowRight","沿箭头核对","查看这个对象实际收到的输入和输出去向","linklike")+'</div>'
}
function openTrace(){
 if(sel.length!==1||comparing)return;
 const graph=traceGraph(current),{nodes,before,after,segments}=graph;
 const start=graph.resolve(sel[0]);if(!start)return;
 const issues=paperFindings().filter(x=>x.warning);
 let focus=start,dir=before.has(start)||!after.has(start)?"in":"out",deep=false,back=[];
 const title=k=>titleOf(nodes.get(k))||k;
 const pinName=s=>s.includes("--")?s.split("--")[1].replace(/^r(\d+)c(\d+)$/,"第 $1 行 · 第 $2 列"):"";
 showDialog("沿箭头核对",
   '<div id="traceBox"><div class="traceMenu"><button id="traceBack" class="outline">返回</button>'+
   '<div id="traceWhere" aria-live="polite"></div><button id="traceLocate" class="outline">定位到画布</button></div>'+
   '<div class="traceMenu"><button id="traceIn">输入</button><button id="traceOut">去向</button>'+
   '<label><input id="traceDeep" type="checkbox"> 展开整条路径</label></div>'+
   '<div id="traceDiagram"></div><div id="traceSummary" aria-live="polite"></div>'+
   '<div id="traceFlags"></div><div id="traceList"></div>'+
   '<p class="note" id="traceScope"></p></div>');
 $("dialog").classList.add("wide");
 const svg=art.cloneNode(true);svg.removeAttribute("id");svg.setAttribute("aria-label","实际连接的图面");
 for(const n of svg.querySelectorAll("[id]"))n.removeAttribute("id");
 svg.style.width="100%";svg.style.height="auto";svg.style.aspectRatio=D.width+"/"+D.height;
 $("traceDiagram").append(svg);
 const pins=document.createElementNS(ns,"g");
 pins.style.pointerEvents="none";svg.append(pins);
 function open(k){
   if(!nodes.has(k)||focus===k)return;
   back.push({focus,dir,deep});focus=k;render()
 }
 function locate(id){$("dialog").close();reveal(id)}
 function render(){
   const incoming=dir==="in",side=incoming?"a":"b",direct=(incoming?before:after).get(focus)||[];
   const near=segments.get(focus)||[],{keys,wires,pins:ports}=graph.walk(focus,dir,deep);
   const childIds=new Set(keys);
   for(const n of nodes.values()){
     let p=n;const seen=new Set();
     while(p?.parent&&!seen.has(p.id)){
       seen.add(p.id);
       if(keys.has(p.parent)){childIds.add(n.id);break}
       p=nodes.get(p.parent)
     }
   }
   for(const el of svg.children)if(el.dataset.node){
      const k=el.dataset.node;
      el.style.opacity=childIds.has(k)||wires.has(k)?"1":".14";
      el.style.cursor=keys.has(k)&&k!==focus?"pointer":"default";
      el.onclick=()=>{if(keys.has(k))open(k)}
   }
   pins.replaceChildren();
   const ring=(b,color,pad,stroke)=>{
     if(!b||b.length<4)return;
     const [x,y,r,s]=b,rect=document.createElementNS(ns,"rect");
     for(const [key,val] of Object.entries({x:x-pad,y:y-pad,width:r-x+2*pad,height:s-y+2*pad,
          fill:"none",stroke:color,"stroke-width":stroke,rx:Math.min(2,pad)}))rect.setAttribute(key,val);
     pins.append(rect)
   };
   ring(box(focus),"#075E55",2,1.2);
   for(const name of ports)ring(reading_box(activeScene,name),"#BE4B25",.95,.88);
   $("traceWhere").innerHTML='<strong>'+h(title(focus))+'</strong><small>'+h(focus)+'</small>';
   $("traceBack").disabled=!back.length;
   $("traceIn").setAttribute("aria-pressed",String(incoming));
   $("traceOut").setAttribute("aria-pressed",String(!incoming));$("traceDeep").checked=deep;
   const src=new Set(direct.map(e=>e[side]));
   $("traceSummary").textContent=(incoming?"直接输入":"直接去向")+"　"+src.size+" 个对象 · "+direct.length+" 条箭头"+
     (deep?"　展开后 "+(keys.size-1)+" 个关联对象 · "+wires.size+" 条箭头":"");
   const check=issues.filter(({r})=>r.ids.some(k=>keys.has(k)||wires.has(k))||r.edge?.includes(focus));
   $("traceFlags").innerHTML=check.map(({r,warning})=>'<div class="ovNotice">'+h(r.name+" · "+warning)+'</div>').join("");
   $("traceList").innerHTML=direct.map((edge,i)=>{
     const other=edge[side],from=pinName(edge.from),to=pinName(edge.to);
     return '<div class="traceRow"><button data-follow="'+i+'"><b>'+h(title(other))+'</b><span>'+
       h((from||edge.a)+" → "+(to||edge.b))+'</span></button>'+
       '<button data-wire="'+i+'" class="outline">选中连线</button></div>'
   }).join("")+(direct.length?"":'<div class="traceEnd">这里没有可追踪的'+(incoming?"输入":"输出")+'箭头。</div>');
   for(const b of all("[data-follow]",$("traceList")))b.onclick=()=>open(direct[+b.dataset.follow][side]);
   for(const b of all("[data-wire]",$("traceList")))b.onclick=()=>locate(direct[+b.dataset.wire].id);
   $("traceScope").textContent=(focus===start&&(sel[0]!==start||part)?"按所属对象显示。":"")+
     "只沿可见、已绑定的箭头核对。橙框是直接绑定的部件，整组连线无法推断单格依赖。"+
     (near.length?"当前对象另有 "+near.length+" 条无箭头连接，请看原图核对分叉或注释。":"");
   $("traceList").scrollTop=0
 }
 $("traceLocate").onclick=()=>locate(focus);
 $("traceBack").onclick=()=>{if(back.length){({focus,dir,deep}=back.pop());render()}};
 $("traceIn").onclick=()=>{dir="in";render()};$("traceOut").onclick=()=>{dir="out";render()};
 $("traceDeep").onchange=e=>{deep=e.target.checked;render()};
 render()
}
