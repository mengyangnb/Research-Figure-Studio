// Compound objects retain their child IDs so arrows never depend on screen coordinates.
function childrenOf(ids,links=false){
 const list=members(ids,false);
 if(links)for(const d of D.nodes)if(d.kind==="link"&&list.includes(owner(d.a))&&list.includes(owner(d.b))&&!list.includes(d.id))list.push(d.id);
 return list
}
function outerFrame(n){
 let p=n,seen=new Set();
 while(p?.parent&&!seen.has(p.id)){
  seen.add(p.id);const parent=active(p.parent);if(!parent)break;
  if(parent.frameGroup)n=parent;
  p=parent
 }
 return n
}
function frameBounds(id,scene=activeScene){
 return childrenOf([id]).reduce((b,k)=>active(k).hidden?b:merged(b,scene.groups[k].box),[])
}
function getRect(b){return {x:(b[0]+b[2])/2,y:(b[1]+b[3])/2,w:b[2]-b[0],h:b[3]-b[1]}}
function rescaleParts(n,fx,fy,f){
 for(const p of Object.values(n.parts||{})){
   for(const [k,a] of [["dx",fx],["dy",fy],["w",fx],["h",fy],["size",f],["lw",f]])if(typeof p[k]==="number")p[k]=roundPt(p[k]*a)
 }
}
function resizeModule(n,sx,sy,fontsToo=true){
 if(n.locked||!Number.isFinite(sx+sy)||Math.min(sx,sy)<=0||n.kind==="link")badPatch("这个对象无法按给定尺寸缩放。");
 if(["image","dot"].includes(n.kind)){const f=sx===1?sy:sy===1?sx:Math.min(sx,sy);sx=f;sy=f}
 const list=childrenOf([n.id],true);
 const t=fontsToo?Math.min(sx,sy):1;
 const mul=(v,a)=>roundPt(v*a);
 for(const id of list){
   const v=active(id);
   if(v.locked&&v.id!==n.id)badPatch("组内有锁定项，请先解锁。");
   const [fx,fy]=["image","dot"].includes(v.kind)?[Math.min(sx,sy),Math.min(sx,sy)]:[sx,sy];
   if(v.kind==="link"){
     if(v.via?.length){delete v.via;v.route="x"}
     if(Array.isArray(v.gap))v.gap=v.gap.map(x=>mul(x,t));else v.gap=mul(v.gap??1.2,t);
     v.arrow=mul(v.arrow??3.4,t);v.lw=mul(v.lw??.8,t);continue
   }
   if(v!==n){
      v.x=mul(v.x||0,sx);v.y=mul(v.y||0,sy);
      for(const [axis,dep] of Object.entries(v.align_to||{}))if(list.includes(dep[0]))dep[1]=mul(dep[1],axis==="x"?sx:sy)
   }
   if(v.w)v.w=Math.max(.1,mul(v.w,fx));if(v.h)v.h=Math.max(.1,mul(v.h,fy));
   if(v.kind==="label"){
     if(t!==1)v.size=Math.max(1,mul(getsize(D,v.size??"body"),t));
     if(v.max_w)v.max_w=mul(v.max_w,fx)
   }
   if(v.kind==="path"){
     v.points=v.points.map(([x,y])=>[mul(x,fx),mul(y,fy)]);
     if(v.arrow)v.arrow=mul(v.arrow,t)
   }
   if(v.kind==="grid"){
     v.gap=mul(v.gap??.55,Math.min(fx,fy));
     if(v.layers>1)v.step=mul(v.step??1.7,Math.min(fx,fy))
   }
   if(v.shadow){let [x,y]=v.lift||[1.4,1.6];v.lift=[mul(x,fx),mul(y,fy)]}
   if(v.lw)v.lw=mul(v.lw,t);
   rescaleParts(v,fx,fy,t)
 }
}
function groupObjects(keys){
 const list=roots(keys);
 if(list.length<2)throw Error("请先 Shift 多选两个以上独立对象。");
 if(list.some(id=>active(id).parent))throw Error("所选对象含有已关联的子项，请选择它的外层模块。");
 const b=getRect(list.reduce((u,id)=>merged(u,frameBounds(id)),[]));
 const id=newId("group_"),group={id,kind:"rect",frameGroup:true,alias:"组合 "+(D.nodes.filter(n=>n.frameGroup).length+1),fill:"",...b};
 for(const key of list){
    const n=active(key),g=geom(key);
    n.parent=id;n.x=g.x-b.x;n.y=g.y-b.y;delete n.align_to
 }
 const idx=D.nodes.findIndex(d=>list.includes(d.id));
 D.nodes.splice(Math.max(0,idx),0,group);
 sel=[id];part=""
}
function ungroupObject(id){
 const n=active(id);if(!n?.frameGroup)throw Error("请选中一个组合。");
 const kids=D.nodes.filter(v=>v.parent===id);
 for(const k of kids){
   k.x=geom(k.id).x;k.y=geom(k.id).y;
   if(n.parent){k.parent=n.parent;k.x-=geom(n.parent).x;k.y-=geom(n.parent).y}else delete k.parent
 }
 // Keep an invisible anchor for any external wire that explicitly used the frame.
 const attached=D.nodes.some(v=>v.kind==="link"&&[owner(v.a),owner(v.b)].includes(id)||Object.values(v.align_to||{}).some(dep=>dep[0]===id));
 if(attached){n.frameGroup=false;n.alias="组合连接锚点";n.anchorOnly=true;n.fill="";n.stroke="";n.shadow=""}
 else D.nodes=D.nodes.filter(d=>d.id!==id);
 sel=kids.map(v=>v.id);part=""
}
function workInside(ids){
 const keys=roots(ids);
 if(keys.length<2)return keys;
 const panel=keys.find(k=>active(k).kind==="rect"&&keys.every(j=>j===k||hit(box(k),center(box(j)))));
 return panel?keys.filter(k=>k!==panel):keys
}
function localPlan(op,axis,ids){
 const keys=op==="layout"?workInside(ids):roots(ids);
 if(op==="layout"&&axis==="focus"&&keys.length===1){resizeModule(active(keys[0]),1.12,1.12,true);return}
 if(keys.length<(op==="space"?3:2))throw Error(op==="space"?"等距分布需要至少三个对象。":"请选择两个以上的独立模块。");
 const scene=render_model(D,fonts);
 const values=keys.map(id=>{
    const g=scene.groups[id],n=active(id);
    const b=op==="layout"?frameBounds(id,scene):n.w?[g.x-n.w/2,g.y-n.h/2,g.x+n.w/2,g.y+n.h/2]:g.box;
    return {n,id,b,...getRect(b),gx:g.x,gy:g.y}
 });
 const dim=["x","l","r","left","right","centerX"].includes(axis)?0:1;
 const shift=(v,a)=>shiftGroup(v.n,dim===0?a:0,dim===1?a:0);
 if(op==="align"){
   const pos=["centerX","centerY","x","y"].includes(axis)?"middle":["l","t","left","top"].includes(axis)?"start":"end";
   const edge=v=>pos==="middle"?(dim?v.y:v.x):v.b[dim+(pos==="end"?2:0)];
   const k=pos==="middle"?edge(values[0]):(pos==="start"?Math.min:Math.max)(...values.map(edge));
   for(const a of values)shift(a,k-edge(a));return
 }
 if(op==="space"){
   values.sort((a,b)=>dim?a.y-b.y:a.x-b.x);
   const length=v=>v.b[dim+2]-v.b[dim];
   let s=values[0].b[dim];
   const gap=(values.at(-1).b[dim+2]-s-values.reduce((v,a)=>v+length(a),0))/(values.length-1);
   if(gap<-.01)throw Error("可用长度不足。请先拉开首尾两个模块。");
   for(const a of values){shift(a,s-a.b[dim]);s+=length(a)+gap}
   return
 }
 if(op!=="layout")throw Error("未知布局。");
 const total=getRect(values.reduce((b,item)=>merged(b,item.b),[]));
 if(axis==="focus"){
   const mid=values[0];resizeModule(mid.n,1.12,1.12,true);
   for(const a of values.slice(1))resizeModule(a.n,.94,.94,true);return
 }
 const cols=axis==="row"?values.length:axis==="column"?1:Math.max(1,Math.ceil(values.length/2));
 const rows=Math.ceil(values.length/cols);
 // Preserve reading order when changing the number of rows.
 values.sort((a,b)=>Math.abs(a.y-b.y)<Math.min(a.h,b.h)*.6?a.x-b.x:a.y-b.y);
 const wx=Array(cols).fill(0),hy=Array(rows).fill(0);
 for(const [i,v] of values.entries()){
    wx[i%cols]=Math.max(wx[i%cols],v.w);
    hy[Math.floor(i/cols)]=Math.max(hy[Math.floor(i/cols)],v.h)
 }
 const sum=a=>a.reduce((v,n)=>v+n,0),pad=4;
 const f=Math.min(1.15,(total.w-pad*(cols-1))/sum(wx),(total.h-pad*(rows-1))/sum(hy));
 if(f<.51)throw Error("选区过窄，按此方向重排会使文字难以阅读。请加入上下相邻的模块或换一个布局。");
 const step=(vs,size,i)=>vs.length===1?size/2:sum(vs.slice(0,i))*f+vs[i]*f/2+i*(size-sum(vs)*f)/(vs.length-1);
 for(const [i,v] of values.entries()){
   const targetX=total.x-total.w/2+step(wx,total.w,i%cols),targetY=total.y-total.h/2+step(hy,total.h,Math.floor(i/cols));
   if(Math.abs(f-1)>.001)resizeModule(v.n,f,f,true);
   shiftGroup(v.n,targetX-v.gx-(v.x-v.gx)*f,targetY-v.gy-(v.y-v.gy)*f)
 }
 // Reanchor internal connections to face one another. External connections keep their identities.
 const graph=render_model(D,fonts),inside=new Set(childrenOf(keys));
 for(const e of D.nodes)if(e.kind==="link"&&!e.locked&&inside.has(owner(e.a))&&inside.has(owner(e.b))&&!e.a.includes("--")&&!e.b.includes("--")){
   const u=owner(e.a),v=owner(e.b);
   const au=graph.groups[u],bv=graph.groups[v],dx=bv.x-au.x,dy=bv.y-au.y;
   const sides=Math.abs(dx)>Math.abs(dy)?(dx>=0?["e","w","x"]:["w","e","x"]):(dy>=0?["s","n","y"]:["n","s","y"]);
   e.a=u+"."+sides[0];e.b=v+"."+sides[1];e.route=sides[2];delete e.via;delete e.a_offset;delete e.b_offset
 }
}
function improveWires(ids){
 const involved=new Set(childrenOf(ids));
 const scene=render_model(D,fonts);
 const candidates=D.nodes.filter(n=>n.kind==="link"&&!n.hidden&&!n.locked&&[n.id,owner(n.a),owner(n.b)].some(k=>involved.has(k)));
 let count=0;
 for(const n of candidates){
   const boxes=D.nodes.filter(v=>!v.hidden&&!v.frameGroup&&["label","image","grid","vector"].includes(v.kind)&&![owner(n.a),owner(n.b)].includes(v.id)).map(v=>scene.groups[v.id].box);
   let p=scene.groups[n.id].parts[0].pts,u=p[0],v=p.at(-1);
   const score=pts=>{
      let collisions=0,dist=0;
      for(let i=1;i<pts.length;i++){
        const a=pts[i-1],b=pts[i],len=Math.hypot(b[0]-a[0],b[1]-a[1]);
        if(len<.001)continue;
        dist+=len;
        for(const box of boxes)if(segment_hits_label(a,b,box))collisions++;
        if(i===pts.length-1&&len<(n.arrow??3.4))dist+=60
      }
      return collisions*20000+dist+pts.length*2
   };
   let best=score(p),way=null;if(best<20000)continue;
   const choices=[[[u[0],v[1]]],[[v[0],u[1]]]];
   const hits=boxes.filter(b=>p.slice(1).some((q,i)=>segment_hits_label(p[i],q,b)));
   for(const b of hits){
      for(const x of [b[0]-3,b[2]+3])if(x>1&&x<D.width-1)choices.push([[x,u[1]],[x,v[1]]]);
      for(const y of [b[1]-3,b[3]+3])if(y>1&&y<D.height-1)choices.push([[u[0],y],[v[0],y]])
   }
   for(const path of choices){
      const z=score([u,...path,v]);
      if(z<best&&z<20000){best=z;way=path}
   }
   if(way){n.via=way;n.route="direct";count++}
 }
 return count
}
function commitPlan(fn,summary,allowOverflow=false){
 if(comparing)return false;
 const before=JSON.stringify(D),s=sel.slice(),fragment=part;
 try{
   fn();
   const scene=render_model(D,fonts);
   const bad=layout_review(D,scene).find(([id,type])=>["anchor","glyph"].includes(type)||(!allowOverflow&&type==="bounds"&&!issues.some(z=>z.type===type&&z.id===id)));
   if(bad)throw Error("修改会导致对象越界、缺字或失去连接，已保留原图。");
   if(JSON.stringify(D)===before){toast("当前对象已经满足此设置。");return true}
   const resize=JSON.parse(before).width!==D.width||JSON.parse(before).height!==D.height;
   lastAiUndo="";tab="props";paint();remember(before);paperInfo();scheduleSave();
   if(resize)fit(1);
   statusAI(summary+(issues.length?" · "+issues.length+" 处排版提示":" · 可以撤销"),issues.length?"error":"good");
   return true
 }catch(err){D=JSON.parse(before);sel=s;part=fragment;paint();toast(err.message,5200);statusAI(err.message,"error");return false}
}
function arrangeAction(a){
 if(a==="arrange"){
   const grouped=sel.length===1&&chosen()?.frameGroup;
   panelWide("选区设计",note("仅修改选择的对象及跟随项。外部连线保持连接。新布局会在当前选区内排放，空间不足时保留原图。")+
     '<div class="gridmenu">'+popButton("plan:group","组合","让若干对象一起拖动和缩放","Group")+
     popButton("plan:ungroup","取消组合",grouped?"拆开当前组合":"先选中一个组合","Boxes")+
     popButton("plan:row","横向排列","按阅读顺序置于一行","Columns3")+
     popButton("plan:column","纵向排列","从上至下依次排放","Rows3")+
     popButton("plan:grid","上下两层","按两层重新分配空间","LayoutGrid")+
     popButton("plan:focus","突出核心","放大首选模块，收小其他模块","Scan")+
     popButton("plan:match","统一外观","沿用首选对象的配色与样式","Pipette")+
     popButton("plan:wires","连线避让","尝试绕开文字、图片与特征矩阵","Waypoints")+
     '</div>'+note("Shift 多选，Ctrl / ⌘ G 编组。双击进入文字或格子，按住 Alt 单击可单独移动组内元素。"));
   return
 }
 const mode=a.split(":")[1];$("dialog").close();
 if(!sel.length||part||comparing){toast("请先选中有待调整的完整对象。");return}
 if(sel.some(k=>active(k).locked)){toast("选区含锁定对象，请先解锁或移出选区。");return}
 const names={group:"已组合",ungroup:"已取消组合",match:"已同步样式",wires:"已重新布线",grid:"已排为上下两层",column:"已纵向排列",row:"已横向排列",focus:"已放大首选模块"};
 commitPlan(()=>{
   if(mode==="group")groupObjects(sel);
   else if(mode==="ungroup")ungroupObject(sel[0]);
   else if(mode==="wires"){if(!improveWires(sel))throw Error("没有找到可改善的穿字连线。")}
   else if(mode==="match"){
      const ref=styleTarget(chosen(),"");
      if(!ref||sel.length<2)throw Error("请选择两个以上的同类对象。");
      for(const k of sel.slice(1)){
         const n=active(k),to=styleTarget(n,"");if(to?.type!==ref.type)throw Error("这里只匹配同类对象。");
         for(const key of ref.keys)if(key in ref.data)n[key]=copy(ref.data[key]);else delete n[key]
      }
   }else{localPlan("layout",mode,sel);drawArt();improveWires(sel)}
 },names[mode]||"选区已更新")
}
