let cursorPt=null;
function members(keys,links=true){
 const ids=new Set(keys);
 for(let j=0;j<D.nodes.length;j++){
   let changed=false;
   for(const n of D.nodes)if(!ids.has(n.id)&&ids.has(n.parent)){ids.add(n.id);changed=true}
   if(!changed)break
 }
 if(links)for(const n of D.nodes)if(n.kind==="link"&&[n.a,n.b].some(x=>ids.has(owner(x))))ids.add(n.id);
 return [...ids]
}
const owner=x=>x.split(".")[0].split("--")[0];
function roots(ids){
 return ids.filter(k=>{
   let a=active(k);
   if(!a||a.locked||a.kind==="link")return false;
   const seen=new Set();
   while(a?.parent&&!seen.has(a.id)){
      if(ids.includes(a.parent))return false;
      seen.add(a.id);a=active(a.parent)
   }
   return true
 })
}
function setTool(next){
 if(comparing)return;
 mode=next;pendingLink=null;dropKit="";
 all("[data-mode]").forEach(b=>b.classList.toggle("on",b.dataset.mode===mode));
 $("status").textContent=({select:"双击改细节 · 右击选下层 · Shift 多选",hand:"拖动画布 · 双指缩放",link:"单击起点对象，再选择终点",label:"在画布上单击，输入文字",grid:"在画布上单击，添加矩阵",rect:"在画布上单击，添加矩形"})[mode];
 stage.style.cursor=mode==="hand"?"grab":mode==="select"?"default":"crosshair";drawSelection()
}
function xy(e){let r=paper.getBoundingClientRect();return [(e.clientX-r.x)/ratio,(e.clientY-r.y)/ratio]}
function hit(b,p,pad=0){
 return b&&p[0]>=b[0]-pad&&p[1]>=b[1]-pad&&p[0]<=b[2]+pad&&p[1]<=b[3]+pad
}
function distance(p,a,b){
 const x=b[0]-a[0],y=b[1]-a[1],t=Math.max(0,Math.min(1,((p[0]-a[0])*x+(p[1]-a[1])*y)/(x*x+y*y||1)));
 return Math.hypot(p[0]-a[0]-t*x,p[1]-a[1]-t*y)
}
function inMark(a,p){
 if(!hit(a.box,p))return false;
 if(a.kind==="dot"){
   const r=Math.hypot((p[0]-a.x)*2/a.w-1,(p[1]-a.y)*2/a.h-1);
   return a.fill?r<=1:Math.abs(r-1)<=a.lw/Math.min(a.w,a.h)+1/ratio/Math.min(a.w,a.h)
 }
 if(a.kind==="rect"&&!a.fill)return !!a.stroke&&!hit(a.box,p,-a.lw-.4/ratio);
 if(a.kind!=="path")return true;
 let inside=false;
 for(let i=0,j=a.pts.length-1;i<a.pts.length;j=i++){
   const [x,y]=a.pts[i],[u,v]=a.pts[j];
   if((y>p[1])!==(v>p[1])&&p[0]<(u-x)*(p[1]-y)/(v-y)+x)inside=!inside;
   if(a.stroke&&distance(p,a.pts[i],a.pts[j])<=a.lw/2)return true
 }
 return inside
}
function pick(p,exclude="",ignoreLinks=false,layers=null){
 const items=current.nodes;
 for(let i=items.length-1;i>=0;i--){
    const n=items[i],g=geom(n.id);
    if(n.id===exclude||n.hidden||n.anchorOnly||!g||ignoreLinks&&n.kind==="link"||!hit(g.box,p,4/ratio))continue;
    for(let j=g.parts.length-1;j>=0;j--){
      const a=g.parts[j];
      if(a.part==="shadow")continue;
      if(a.kind==="path"&&!a.fill){
        if(a.pts.slice(1).some((e,k)=>distance(p,a.pts[k],e)<Math.max(a.lw,4.2/ratio))||a.tip?.length&&hit([a.tip[0][0]-1,a.tip[0][1]-1,a.tip[0][0]+1,a.tip[0][1]+1],p)){
          if(!layers)return {node:n,part:a.part};
          layers.push({node:n,part:a.part,piece:a})
        }
        continue
      }
      if(n.kind==="vector"&&!inMark(a,p))continue;
      if(a.part==="frame"&&hit(a.box,p,-1/ratio))continue;
      if(hit(a.box,p,a.kind==="text"?1.6/ratio:0)){
        if(!layers)return {node:n,part:a.part};
        if(!n.frameGroup&&a.part!=="frame"&&(!["dot","rect"].includes(a.kind)||inMark(a,p)))
          layers.push({node:n,part:a.part,piece:a})
      }
    }
    if(!layers&&["grid","label"].includes(n.kind)&&hit(g.box,p))return {node:n,part:""}
 }
 return null
}
function layersAt(p){
 const layers=[],seen=new Set();
 pick(p,"",false,layers);
 return layers.filter(t=>{
   const key=t.node.id+"--"+t.part;
   if(seen.has(key))return false;
   seen.add(key);return true
 })
}
function selectableMark({node,part}){
 return (node.kind==="grid"&&/^r\d+c\d+$/.test(part))||(node.kind==="vector"&&part!=="frame"&&part!=="shadow")
}
function chooseAtPoint(entries){
 const list=entries.map(({node:n,part:k,piece:a},i)=>{
   const partName=n.kind==="grid"?k.replace(/^r(\d+)c(\d+)$/,"第 $1 行 · 第 $2 列"):n.kind==="vector"?k:"";
   const color=[a.fill,a.color,a.stroke].find(v=>/^#[0-9a-f]{6}$/i.test(v||""))||"#FFFFFF";
   return '<button class="hitTarget" data-hit-index="'+i+'" '+(n.locked?'disabled':'')+'>'+
      '<i style="background:'+color+'"></i><span><b>'+h(titleOf(n)||n.id)+'</b>'+
      '<small>'+h([kindName[n.kind],partName,n.id,n.locked?"已锁定":""].filter(Boolean).join("　"))+
      '</small></span>'+icon("ChevronRight")+'</button>'
 }).join("");
 showDialog("选择这里的图层",note("由上到下排列。直接双击修改文字，按住 Alt 双击选下面的格子或插图细节。")+
   '<div class="hitList">'+list+'</div>');
 for(const btn of all("[data-hit-index]",$("dialogBody")))btn.onclick=()=>{
   const t=entries[Number(btn.dataset.hitIndex)];
   if(!t||active(t.node.id)!==t.node||t.node.locked||comparing)return;
   $("dialog").close();tab="props";select([t.node.id],selectableMark(t)?t.part:"");stage.focus({preventScroll:true})
 }
}
stage.addEventListener("contextmenu",e=>{
 if(e.target===$("inline")||inlineId||comparing||drag||mode!=="select"||e.shiftKey||space)return;
 const entries=layersAt(xy(e));if(entries.length<2)return;
 e.preventDefault();chooseAtPoint(entries)
});
function promote(match,p,alt=false){
 if(!match)return null;
 const n=match.node;
 if(!alt&&outerFrame(n)!==n)return outerFrame(n);
 if(!alt&&n.kind==="label"&&n.parent&&active(n.parent)&&hit(box(n.parent),p)&&!active(n.parent).hidden)return active(n.parent);
 return n
}
function nearestAnchor(n,pt){
 const b=selectedBoxSimple(n.id),c=center(b);
 const sides=[["w",[b[0],c[1]]],["e",[b[2],c[1]]],["n",[c[0],b[1]]],["s",[c[0],b[3]]]];
 const diff=([s,u])=>Math.hypot(u[0]-pt[0],u[1]-pt[1]);
 sides.sort((a,b)=>diff(a)-diff(b));return n.id+"."+sides[0][0]
}
function pairAnchors(a,b){
 const left=center(box(a.id)),right=center(box(b.id));
 const x=right[0]-left[0],y=right[1]-left[1],hor=Math.abs(x)>=Math.abs(y);
 const names=hor?(x>=0?["e","w"]:["w","e"]):(y>=0?["s","n"]:["n","s"]);
 return {a:a.id+"."+names[0],b:b.id+"."+names[1],route:hor?"x":"y"}
}
function newId(stem){
 let i=1;
 while(D.nodes.some(n=>n.id===stem+i))i++;
 return stem+i
}
function addNode(n){
 transaction(()=>{
  if(n.kind==="link"){
    const j=D.nodes.findIndex(v=>v.kind==="label");
    D.nodes.splice(j<0?D.nodes.length:j,0,n)
  }else D.nodes.push(n)
 });
 setTool("select");select([n.id])
}
function newAt(p){
 const kind=mode,params={x:roundPt(p[0]),y:roundPt(p[1]),id:newId(kind+"_"),kind};
 if(kind==="label"){
   addNode({...params,text:"文字",size:9});beginText(params.id);return
 }
 if(kind==="grid")addNode({...params,w:23,h:23,rows:4,cols:4,fill:"#78A3C8",gap:.5});
 if(kind==="rect")addNode({...params,w:51,h:23,fill:"#D7E6F5"})
}
function connectNode(target){
 if(!target||target.kind==="link")return;
 if(!pendingLink){pendingLink=target.id;drawSelection();$("status").textContent="现在选择终点 · Esc 取消";return}
 if(pendingLink===target.id){toast("请选择另一个对象。");return}
 const points=pairAnchors(active(pendingLink),target);
 addNode({id:newId("arrow_"),kind:"link",...points,stroke:"#243747",lw:.8,arrow:3.4,gap:1.5})
}
function getHandle(p){
 if(!sel.length||part||sel.length>1)return -1;
 return handlePoints(sel[0]).findIndex(q=>Math.hypot(q[0]-p[0],q[1]-p[1])*ratio<=7.5)
}
function mouseDown(e){
 if(e.target===$("inline")||e.button===2)return;
 if(inlineId)commitText();
 const p=xy(e);cursorPt=p;stage.focus({preventScroll:true});
 if(space||mode==="hand"||e.button===1){
   drag={type:"pan",client:[e.clientX,e.clientY],scroll:[stage.scrollLeft,stage.scrollTop]};
   stage.style.cursor="grabbing";stage.setPointerCapture(e.pointerId);return
 }
 if(comparing)return;
 if(dropKit){const k=dropKit;setTool("select");insertKit(k,p);return}
 const recognized=pick(p,"",mode==="link"),n=promote(recognized,p,e.altKey);
 if(mode==="link"){connectNode(n);return}
 if(mode!=="select"){
   e.preventDefault();
   if(hit([0,0,D.width,D.height],p))newAt(p);
   return
 }
 const handle=getHandle(p);
 const base={start:p,prior:JSON.stringify(D),moved:false,client:[e.clientX,e.clientY]};
 if(handle>=0){
    const id=sel[0],n=active(id);
    if(n.kind==="link"){
       let a=geom(id).parts[0].pts;
       drag={...base,type:"linkend",key:handle===0?"a":"b",id,static:handle===0?a[a.length-1]:a[0]}
    }else drag={...base,type:"resize",id,corner:handle,original:copy(n),b:selectedBox(id)}
 }else if(!n){
   if(!e.shiftKey)select([]);
   drag={...base,type:"marquee",rect:[...p,...p],existing:sel.slice()}
 }else{
    if(e.shiftKey){select(sel.includes(n.id)?sel.filter(x=>x!==n.id):[...sel,n.id]);return}
    const nextPart=(e.altKey||part&&sel[0]===n.id)&&["grid","label","vector"].includes(n.kind)&&recognized.part?recognized.part:"";
    if(!sel.includes(n.id)||sel.length===1&&part!==nextPart)select([n.id],nextPart,recognized.part);
    else{prevPart=recognized.part;tab="props";showProps()}
    if(n.locked||n.kind==="link"||part&&!["grid","vector"].includes(n.kind))return;
    const movable=roots(sel);if(!movable.length)return;
    const total=movable.reduce((b,id)=>merged(b,selectedBox(id)),[]);
    drag={...base,type:"move",movable,total,anchors:snapTargets(movable),micro:part}
 }
 if(drag)stage.setPointerCapture(e.pointerId)
}
function selectedBoxSimple(id){
 const d=active(id),g=geom(id);
 return d.w&&d.h?[g.x-d.w/2,g.y-d.h/2,g.x+d.w/2,g.y+d.h/2]:g.box
}
function snapTargets(ids){
 const avoid=members(ids,false);
 const out=[[[D.width/2,0,D.height]],[[D.height/2,0,D.width]]];
 for(const n of D.nodes){
    if(n.hidden||avoid.includes(n.id)||n.kind==="link"||n.kind==="path")continue;
    const b=selectedBoxSimple(n.id),c=center(b);
    for(const axis of [0,1]){
      for(const v of [b[axis],c[axis],b[axis+2]])out[axis].push([v,b[1-axis],b[3-axis]])
    }
 }
 return out
}
function snapTo(delta){
 const b=drag.total,c=center(b);
 for(const i of [0,1]){
    let offset=4/ratio,mate=null;
    for(const p of drag.anchors[i]){
      for(const v of [c[i],b[i],b[i+2]]){
         const gap=p[0]-v-delta[i];
         if(Math.abs(gap)<Math.abs(offset)){offset=gap;mate=p}
      }
    }
    if(mate){
      delta[i]+=offset;
      const min=Math.min(mate[1],b[1-i]+delta[1-i])-6/ratio,max=Math.max(mate[2],b[3-i]+delta[1-i])+6/ratio;
      markLines.push(i?[min,mate[0],max,mate[0]]:[mate[0],min,mate[0],max])
    }
 }
 return delta
}
function mouseMove(e){
 if(e.target===$("inline"))return;
 cursorPt=xy(e);
 if(!drag){
   if(comparing)return;
   if(dropKit){stage.style.cursor="crosshair";return}
   const h=getHandle(cursorPt),obj=promote(pick(cursorPt,"",mode==="link"),cursorPt,e.altKey);
   hoverId=obj?.id||"";
   stage.style.cursor=space||mode==="hand"?"grab":mode!=="select"?"crosshair":h>=0?(chosen()?.kind==="link"?"crosshair":h%2?"nesw-resize":"nwse-resize"):!obj?"default":obj.locked?"not-allowed":obj.kind==="label"?"text":obj.kind==="link"?"pointer":"move";
   drawSelection();return
 }
 if(drag.type==="pan"){
   stage.scrollLeft=drag.scroll[0]+drag.client[0]-e.clientX;stage.scrollTop=drag.scroll[1]+drag.client[1]-e.clientY;return
 }
 if(!drag.moved&&Math.hypot(e.clientX-drag.client[0],e.clientY-drag.client[1])<2.5)return;
 drag.moved=true;
 const [x,y]=cursorPt;markLines=[];hoverId="";
 if(drag.type==="marquee"){
    const [u,v]=drag.start;
    drag.rect=[Math.min(x,u),Math.min(y,v),Math.max(x,u),Math.max(y,v)];drawSelection();return
 }
 if(drag.type==="linkend"){
    drag.pt=cursorPt;hoverId=promote(pick(cursorPt,drag.id,true),cursorPt)?.id||"";drawSelection();return
 }
 const orig=JSON.parse(drag.prior),old=new Map(orig.nodes.map(x=>[x.id,x]));
 if(drag.type==="move"){
    let delta=[x-drag.start[0],y-drag.start[1]];
    if(e.shiftKey)delta[Math.abs(delta[0])>Math.abs(delta[1])?1:0]=0;
    if(snapLines&&!e.altKey&&!drag.micro)delta=snapTo(delta);
    for(const id of drag.movable){
       const previous=old.get(id),n=active(id);
       if(drag.micro){
          const t=targetOf(n,drag.micro),b=previous.parts?.[drag.micro]||{};
          t.dx=roundPt((b.dx||0)+delta[0]);t.dy=roundPt((b.dy||0)+delta[1])
       }else{
          n.x=previous.x;n.y=previous.y;if(previous.align_to)n.align_to=previous.align_to;
          shiftGroup(n,...delta)
       }
    }
    stage.style.cursor="move"
 }else if(drag.type==="resize"){
   D=orig;model=old;
   const n=active(drag.id),b=drag.b,anchorPoint=corners(b)[(drag.corner+2)%4],dirX=[0,3].includes(drag.corner)?-1:1,dirY=drag.corner<=1?-1:1;
   let w=Math.max(1,(x-anchorPoint[0])*dirX),ht=Math.max(1,(y-anchorPoint[1])*dirY);
   if(e.shiftKey||n.frameGroup||n.kind==="image"||n.kind==="dot"){
     const f=Math.max(w/drag.original.w,ht/drag.original.h);w=drag.original.w*f;ht=drag.original.h*f
   }
   n.x=drag.original.x;n.y=drag.original.y;
   if(drag.original.align_to)n.align_to=copy(drag.original.align_to);
   shiftGroup(n,dirX*(w-drag.original.w)/2,dirY*(ht-drag.original.h)/2);
   try{resizeModule(n,w/drag.original.w,ht/drag.original.h,true)}
   catch(e){cancelDrag();toast(e.message);return}
 }
 drawArt();drawSelection()
}
function mouseUp(e){
 if(!drag)return;
 const prev=drag;drag=null;markLines=[];hoverId="";
 if(stage.hasPointerCapture(e.pointerId))stage.releasePointerCapture(e.pointerId);
 if(prev.type==="pan"){stage.style.cursor=mode==="hand"?"grab":"default";return}
 if(prev.type==="marquee"){
    const b=prev.rect;
    const allKeys=D.nodes.filter(n=>!n.hidden&&!n.locked&&n.kind!=="link"&&
       hit(b,[box(n.id)[0],box(n.id)[1]])&&hit(b,[box(n.id)[2],box(n.id)[3]])).map(n=>n.id);
    select([...new Set([...prev.existing,...roots(allKeys)])]);return
 }
 if(prev.type==="linkend"&&prev.moved){
    const p=xy(e),node=promote(pick(p,prev.id,true),p),n=active(prev.id);
    if(node&&node.id!==owner(n[prev.key==="a"?"b":"a"])){
       transaction(()=>{n[prev.key]=nearestAnchor(node,p);delete n.via;delete n[prev.key+"_offset"]})
    }else toast("将端点拖到另一个模块、图片或标签上。")
 }
 if(prev.moved&&["move","resize"].includes(prev.type)&&prev.prior!==JSON.stringify(D)){remember(prev.prior);scheduleSave()}
 paint()
}
function cancelDrag(){
 if(drag?.prior)D=JSON.parse(drag.prior);
 drag=null;markLines=[];hoverId="";pendingLink=null;paint()
}
function positionEditor(){
 const g=geom(inlineId);if(!g)return;
 const b=g.box,t=$("inline"),p=g.parts[0];
 t.style.fontSize=Math.min(30,Math.max(15,(p?.size||8.5)*ratio))+"px";
 t.style.fontFamily=p?fonts[p.face].family:"serif";
 t.style.fontWeight=p?.bold?"bold":"normal";
 const lines=t.value.split("\n"),z=parseFloat(t.style.fontSize);
 t.style.height=Math.min(300,Math.ceil(z*1.30*lines.length+16))+"px";
 const w=Math.min(Math.max((b[2]-b[0])*ratio+38,...lines.map(v=>Math.min(2000,v.length*z*.85+36)),140),paper.clientWidth);
 const x=Math.max(w/2,Math.min(paper.clientWidth-w/2,(b[0]+b[2])/2*ratio));
 t.style.width=w+"px";t.style.left=x+"px";t.style.top=((b[1]+b[3])/2)*ratio+"px"
}
function labelValue(n){
 if(!n?.text||!Object.values(n.parts||{}).some(v=>v.text!==undefined))return n?.text||"";
 const seq={run:0,sub:0,sup:0};
 function take(k,t){return n.parts?.[k+(++seq[k])]?.text??t}
 return n.text.split("\n").map(line=>{
   let start=0,out="";
   for(const m of line.matchAll(/\*([^*\n]+)\*|([_^])\{([^}\n]+)\}/g)){
     if(m.index>start)out+=take("run",line.slice(start,m.index));
     out+=m[1]?"*"+take("run",m[1])+"*":m[2]+"{"+take(m[2]==="_"?"sub":"sup",m[3])+"}";
     start=m.index+m[0].length
   }
   return out+(start<line.length?take("run",line.slice(start)):"")
 }).join("\n")
}
function beginText(id){
 if(active(id)?.kind!=="label"||active(id)?.locked)return;
 inlineId=id;const t=$("inline");t.hidden=false;t.value=labelValue(active(id));positionEditor();t.focus();t.select()
}
function commitText(skip=false){
 if(!inlineId)return;
 const n=active(inlineId),t=$("inline"),newValue=t.value.trim(),id=inlineId;
 inlineId="";t.hidden=true;
 if(!skip&&n&&newValue&&labelValue(n)!==newValue)transaction(()=>{n.text=newValue;for(const ov of Object.values(n.parts||{}))delete ov.text});
 if(!skip&&!newValue)toast("文字不能为空。要移除标签，请选中后删除。")
}
$("inline").onkeydown=e=>{
 if(e.isComposing)return;
 if(["Escape","Enter"].includes(e.key)&&!(e.shiftKey&&e.key==="Enter")){e.preventDefault();e.stopPropagation();commitText(e.key==="Escape");stage.focus({preventScroll:true})}
};
$("inline").onblur=()=>commitText();$("inline").oninput=positionEditor;
stage.addEventListener("dblclick",e=>{
 if(e.target===$("inline")||mode!=="select"||e.shiftKey||comparing||space||inlineId)return;
 const point=xy(e);
 const r=(e.altKey&&layersAt(point).find(selectableMark))||pick(point);
 if(!r||r.node.locked)return;
 if(r.node.kind==="label"){e.preventDefault();select([r.node.id]);beginText(r.node.id)}
 else if(["grid","vector"].includes(r.node.kind)&&r.part&&r.part!=="frame"){e.preventDefault();select([r.node.id],r.part)}
});
stage.addEventListener("pointerdown",mouseDown);
stage.addEventListener("pointermove",mouseMove);
stage.addEventListener("pointerup",mouseUp);
stage.addEventListener("pointercancel",cancelDrag);
stage.addEventListener("pointerleave",()=>{if(!drag){hoverId="";drawSelection()}});
stage.addEventListener("wheel",e=>{
 if(e.ctrlKey||e.metaKey){e.preventDefault();fit(zoomLevel*Math.exp(-e.deltaY*.012),[e.clientX,e.clientY])}
},{passive:false});


function arrange(op,axis){
 const ids=roots(sel);if(ids.length<2)return;
 const dim=["x","l","r"].includes(axis)?0:1;
 const values=ids.map(id=>{const b=selectedBoxSimple(id);return {id,b,min:b[dim],max:b[dim+2],mid:center(b)[dim]}});
 const update=(a,v)=>shiftGroup(active(a.id),dim?0:v,dim?v:0);
 transaction(()=>{
   if(op==="align"){
      const key=["x","y"].includes(axis)?"mid":["l","t"].includes(axis)?"min":"max";
      const reference=key==="mid"?values[0].mid:key==="min"?Math.min(...values.map(v=>v.min)):Math.max(...values.map(v=>v.max));
      for(const v of values)update(v,reference-v[key])
   }else if(values.length>=3){
      values.sort((a,b)=>a.mid-b.mid);
      const step=(values[values.length-1].max-values[0].min-values.reduce((a,v)=>a+v.max-v.min,0))/(values.length-1);
      let start=values[0].min;
      for(const v of values){update(v,start-v.min);start+=v.max-v.min+step}
   }
 })
}
function removeSelection(){
 if(part&&sel.length===1){
   if(chosen().locked)return;
   if(chosen().parts?.[part]){panelAction("clearPart");toast("已清除这个部件的单独设置。")}
   else toast("当前只选中一个部件。如需删除对象，请先切换到「整体」。");
   return
 }
 let todo=sel.filter(k=>!active(k)?.locked);if(!todo.length)return;
 const allKeys=members(todo);
 if(allKeys.some(k=>active(k)?.locked)){toast("关联对象中有已锁定的内容，请先解锁。");return}
 const go=()=>transaction(()=>{
    D.nodes=D.nodes.filter(n=>!allKeys.includes(n.id));
    for(const n of D.nodes)if(n.align_to){
       for(const axis of Object.keys(n.align_to))if(allKeys.includes(n.align_to[axis][0])){
          n[axis]=geom(n.id)[axis]-(n.parent?geom(n.parent)[axis]:0);delete n.align_to[axis]
       }
    }
    sel=[];part=""
 });
 if(allKeys.length===todo.length)return go();
 ask("删除关联对象？",`将一并删除 ${allKeys.length-todo.length} 个跟随标签、子对象或连接线。可撤销。`,"确认删除",go)
}
function duplicate(){
 if(!sel.length)return;
 const keys=members(sel,false),cloneOf=new Map(), list=[];
 for(const n of D.nodes)if(keys.includes(n.id)){
    let k=n.id+"_copy",i=0;while(active(k)||list.some(d=>d.id===k))k=n.id+"_copy"+(++i);
    const d={...copy(n),id:k,locked:false};list.push(d);cloneOf.set(n.id,k)
 }
 if(!list.length)return;
 for(const n of list){
    if(n.kind==="link")continue;
    if(n.align_to){for(const a of Object.values(n.align_to))if(cloneOf.has(a[0]))a[0]=cloneOf.get(a[0])}
    if(cloneOf.has(n.parent))n.parent=cloneOf.get(n.parent);
    else shiftGroup(n,5,5)
 }
 const rename=end=>{const key=owner(end);return cloneOf.has(key)?cloneOf.get(key)+end.slice(key.length):end};
 for(const d of D.nodes){
    if(d.kind==="link"&&cloneOf.has(owner(d.a))&&cloneOf.has(owner(d.b))&&!cloneOf.has(d.id)){
       let id=d.id+"_copy";while(active(id)||list.some(x=>x.id===id))id+="_";
       list.push({...copy(d),id})
    }
 }
 for(const l of list.filter(n=>n.kind==="link")){
   l.a=rename(l.a);l.b=rename(l.b);
   if(l.via)l.via=l.via.map(v=>[v[0]+5,v[1]+5])
 }
 transaction(()=>{D.nodes.push(...list);sel=sel.map(id=>cloneOf.get(id)).filter(Boolean);part=""})
}
function hide(key){
 const node=active(key);
 transaction(()=>{node.hidden=!node.hidden;for(const id of members([key]))if(id!==key)active(id).hidden=node.hidden})
}
function shortcuts(){
 return [["描述选区修改","⌘ / Ctrl + K"],["组合 / 取消组合","⌘ G / ⇧ ⌘ G"],["选中组内对象","⌥ + 单击"],["双击文字或矩阵格","编辑内容"],["选文字下的格子或插图","⌥ + 双击"],["重叠位置选图层","右键"],["换行","Shift + Enter"],["复制与应用样式","⌥ ⌘ C / V"],["多选","Shift + 单击"],["拖动画布","空格 + 拖动"],["微调位置","↑ ↓ ← →"],["大步移动","Shift + 方向键"],["复制选中对象","⌘ / Ctrl + D"],["撤销与重做","⌘ Z / ⇧ ⌘ Z"],["另存编辑版","⌘ / Ctrl + S"],["适应画布 / 放大 / 缩小","0 / + / −"],["选择 / 平移 / 图层","V / H / L"],["文字 / 矩形 / 矩阵 / 连线","T / R / G / A"]].map(([k,v])=>`<div class="hotkey"><span>${k}</span><kbd>${/Mac/.test(navigator.platform)?v:v.replaceAll("⌘ / Ctrl","Ctrl").replaceAll("⌘","Ctrl").replaceAll("⌥","Alt").replaceAll("⇧","Shift")}</kbd></div>`)
}
function help(){
 showDialog("画布操作",shortcuts().join("")+
 '<p>单击模块可整体拖动，标签和连线跟随。双击改文字，Shift + Enter 换行，双击矩阵格可单独调色。文字遮住格子时，按住 Alt 双击，或在重叠位置点右键选下层。框选或按 Shift 多选后可对齐、等距分布。</p>'+
 '<p>连线工具依次选两个对象。拖动箭头端点可改接到其他对象。数学变量写成 <b>*z*_{i}</b>，也可以选中属性栏内文字后点击上下标按钮。</p>'+
 '<p>保存编辑版会下载新的 HTML，可离线打开。启动器每次使用独立地址，退出前请保存编辑版。下次从文件夹按钮打开它即可继续调用本机助手。导出的 Python 使用标准库，运行时加 <b>--editor</b> 可以生成新编辑页。</p>')
}
let confirmAction=null;
function ask(title,text,label,fn){
 confirmAction=fn;
 showDialog(title,`<p>${h(text)}</p><div class="row"><button data-act="dismiss" class="outline">取消</button><button data-act="confirm" class="primary">${h(label)}</button></div>`)
}
function act(a){
 if(!a)return;
 if(a==="dismiss"){$("dialog").close();return}
 if(a==="confirm"){$("dialog").close();const fn=confirmAction;confirmAction=null;fn?.();return}
 if(a==="compare"){openCompare();return}
 if(a==="help"){help();return}
 if(a==="layers"){
   $("drawer").hidden=!$("drawer").hidden;$("layers").classList.toggle("on",!$("drawer").hidden);
   showLayers();fit(zoomLevel);return
 }
 if(["less","more","fit"].includes(a)){fit(a==="fit"?1:zoomLevel*(a==="more"?1.25:.8));return}
 if(comparing)return;
 if(featureAction(a)||studioAction(a))return;
 if(a==="snap"){snapLines=!snapLines;paperInfo();return}
 if(["save","svg","pdf","py"].includes(a)){exportAction(a);return}
 if(a==="undo"||a==="redo"){timeTravel(a==="redo");return}
 if(a==="copyStyle"){copyStyle();return}
 if(a==="pasteStyle"){pasteStyle();return}
 if(a==="delete"){removeSelection();return}
 if(a==="copy"){duplicate();return}
 if(a==="picture"||a==="replace"){imageTarget=a==="replace"?sel[0]:"";$("picture").value="";$("picture").click();return}
 if(a==="restore"){ask("恢复打开时的版本？","所有临时修改都能通过撤销找回。","恢复原稿",()=>{transaction(()=>{D=copy(original);sel=[];part=""});fit(1)});return}
 if(a==="check"){tab="check";showProps();return}
 panelAction(a)
}
document.addEventListener("click",e=>{
 const b=e.target.closest("button");
 if(!b)return;
 if(b.dataset.tab){tab=b.dataset.tab;showProps()}
 else if(b.dataset.mode)setTool(b.dataset.mode);
 else if(b.dataset.pick){reveal(b.dataset.pick);if(innerWidth<=1180&&!$("drawer").hidden)act("layers")}
 else if(b.dataset.visibility&&!comparing)hide(b.dataset.visibility);
 else if(b.dataset.quick)setProp(b.dataset.quick,b.dataset.value);
 else act(b.dataset.act)
});
document.addEventListener("keydown",e=>{
 if(e.isComposing||$("dialog").open)return;
 const mod=e.metaKey||e.ctrlKey, key=e.key.toLowerCase();
 if(mod&&key==="g"){e.preventDefault();if(!comparing&&!e.target.closest("input,textarea,select"))arrangeAction(e.shiftKey?"plan:ungroup":"plan:group");return}
 if(mod&&key==="k"){e.preventDefault();$("aiPrompt").focus();return}
 if(mod&&key==="s"){e.preventDefault();if(inlineId)commitText();act("save");return}
 if(e.target.closest("input,textarea,select,[contenteditable]"))return;
 if(mod&&e.altKey&&["KeyC","KeyV"].includes(e.code)){e.preventDefault();act(e.code==="KeyC"?"copyStyle":"pasteStyle");return}
 if(mod&&key==="z"){e.preventDefault();act(e.shiftKey?"redo":"undo");return}
 if(mod&&key==="y"){e.preventDefault();act("redo");return}
 if(mod&&key==="d"){e.preventDefault();act("copy");return}
 if(key==="escape"){
    if(comparing){openCompare();return}
    if(drag)cancelDrag();else if(mode==="select"){select([])}
    setTool("select");return
 }
 if(mod)return;
 if(e.code==="Space"){e.preventDefault();space=true;stage.style.cursor="grab";return}
 if(["+","=","-","0"].includes(key)){e.preventDefault();act(key==="-"?"less":key==="0"?"fit":"more");return}
 if(comparing)return;
 if(key==="delete"||key==="backspace"){e.preventDefault();removeSelection();return}
 if(key==="enter"&&sel.length===1&&chosen().kind==="label"){beginText(sel[0]);return}
 if(key.startsWith("arrow")&&sel.length){
    e.preventDefault();const step=e.shiftKey?2:e.altKey?.1:.5;
    const dx=key==="arrowright"?step:key==="arrowleft"?-step:0,dy=key==="arrowdown"?step:key==="arrowup"?-step:0;
    transaction(()=>{
       for(const id of roots(sel)){
          if(part){const o=targetOf(active(id));o.dx=roundPt((o.dx||0)+dx);o.dy=roundPt((o.dy||0)+dy)}
          else shiftGroup(active(id),dx,dy)
       }
    },"nudge:"+sel.join()+"-"+part, true);return
 }
 if(key==="l"){act("layers");return}
 const m={v:"select",h:"hand",g:"grid",t:"label",a:"link",r:"rect"}[key];if(m)setTool(m)
});
document.addEventListener("keyup",e=>{if(e.code==="Space"){space=false;if(!drag)stage.style.cursor="default"}});
window.addEventListener("blur",()=>{space=false});
$("search").addEventListener("input",showLayers);
$("docname").onchange=e=>{const s=e.target.value.trim();transaction(()=>{if(s)D.name=s});paperInfo()};
$("docname").onkeydown=e=>{if(e.key==="Enter")e.target.blur()};
