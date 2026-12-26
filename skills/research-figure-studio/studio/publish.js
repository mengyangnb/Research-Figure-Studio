// The manuscript panel is local. It compares selected figure terms, quantities and directed edges.
const normalizeFigure=s=>String(s||"").replaceAll("\\Omega","Ω").replaceAll("\\Delta","Δ").replaceAll("\\rightarrow","→")
 .replaceAll("\\to","→").replaceAll("\\mathbf","").replaceAll("−","-").replaceAll("–","-").replace(/[,\s{}$*]/g,"");
function paperFindings(){
 const list=D.manuscript?.checks||[];
 const missingInputs=list.some(r=>r.inputs)?operator_inputs(D):{};
 return list.map((r,i)=>{
   const targets=r.ids.map(k=>active(k));
   const display=targets.map(n=>n?.kind==="label"?labelValue(n):n?.kind==="link"?owner(n.a)+((n.arrow??3.4)>0?" → ":" — ")+owner(n.b):n?titleOf(n):"（已移除）").join(" ");
   let warning="",reason="";
   const ends=v=>[v.a.split(".")[0],v.b.split(".")[0]];
   if(targets.some(n=>!n||n.hidden)){warning="关联对象已移除或隐藏"}
   else if(!r.excerpt){warning="原文中未定位依据"}
   else if(r.edge){
      const n=targets[0];
      if(n.kind!=="link"||owner(n.a)!==r.edge[0]||owner(n.b)!==r.edge[1])warning="数据流方向或端点与核对表不符";
      else if(r.directed&&!(Number(n.arrow??3.4)>0))warning="关键连接线缺少表示方向的箭头";
      else if(r.edge.some(k=>!active(k)||active(k).hidden))warning="连接线端点已隐藏或移除";
      if(!warning&&Array.isArray(r.pins)&&r.pins.some((p,j)=>p&&p!==ends(n)[j]))warning="同一对象内的连接位置已变，请核对行列或通道";
      reason=r.edge.map((k,j)=>r.pins?.[j]||k).join(" → ")+(r.directed?" · 需箭头":"")
   }else if(r.equation){
      reason=r.equation;
      if(normalizeFigure(display)!==normalizeFigure(r.equation))warning="符号或运算顺序与记录不符"
   }else{
      const missing=(r.require||[]).filter(text=>!normalizeFigure(display).includes(normalizeFigure(text)));
      reason=(r.require||[]).join(" · ");
      if(missing.length)warning="请核对 "+missing.join("、")
   }
   if(r.inputs){
      const absent=(missingInputs[r.ids[0]]||[]).filter(k=>r.inputs.includes(k));
      if(absent.length&&!warning)warning="缺少直接输入 · "+absent.join("、");
      reason=(reason?reason+" · ":"")+"应接收 "+r.inputs.join("、")+" 的输入"
   }
   warning=warning||sourceWarning(r);
   const detail=r.pins&&targets[0]?.kind==="link"?ends(targets[0]).join((targets[0].arrow??3.4)>0?" → ":" — "):display;
   return {i,r,display:detail,warning,reason}
 })
}
function manuscriptPanel(){
 const m=D.manuscript;
 let html=block("论文与图稿",reviewButton()+note(m?m.source+" · 本机核对":"打开论文文本比对图中的英文缩写与关键数值。")+elbutton("manuscript:open","BookOpen",m?"切换核对文本":"打开论文文本","选择本地 TeX、Markdown 或 TXT 文件","outline full"));
 if(!m)return html+block("核对范围",note("由 Agent 建图时可绑定原文与公式、符号和箭头。这里临时加载的文本只做字面检查，不会发送给 Codex。"));
 const findings=paperFindings(),n=findings.filter(r=>r.warning).length;
 const heading=findings.length?(n?n+" 处待核对":"已匹配 "+findings.length+" 条记录"):"没有可自动核对的锚点";
 html+=block(heading,note("检查已绑定的文本、符号或连接方向。英文译名以图稿用词为参照。通过不代表全文或实验已经核实。")+
 findings.sort((a,b)=>Number(!!b.warning)-Number(!!a.warning)).map(({i,r,warning})=>
 `<button class="auditLine ${warning?"attention":""}" data-act="manuscript:detail:${i}">${icon(warning?"TriangleAlert":"Check")}<span><b>${h(r.name)}</b><small>${h(warning||r.location)}</small></span>${icon("ChevronRight")}</button>`).join(""));
 return html+block("来源",note("保存编辑版与 Python 会保留必要的短摘录和定位。投稿 PDF、SVG 只包含图面。")+
 elbutton("manuscript:remove","Trash2","移除核对表","","linklike"))
}
function paperDetail(i){
 const item=paperFindings()[i];if(!item)return;
 const {r,warning,display,reason}=item;
 showDialog(r.name,'<p class="soft">'+h(warning||"当前图中对应内容与核对表匹配。")+'</p>'+
 '<b>图面内容</b>'+note(display)+'<b>核对项</b>'+note(reason)+
 '<b>'+h(D.manuscript.source)+" · "+h(r.location)+'</b>'+note(r.excerpt||"没有找到这个词或数值，请回到原文核实。")+
 note(r.note||"只对已绑定的关系进行检查。")+codeDetails(r,i)+
 r.ids.filter(k=>active(k)).map((k,j)=>popButton("manuscript:goto:"+k,"定位 · "+titleOf(active(k)),"","Target")).join(""))
}
$("loadPaper").onchange=async e=>{
 const file=e.target.files[0];if(!file)return;
 if(file.size>5000000||!/\.(txt|tex|md)$/i.test(file.name)){toast("选择 5 MB 以内的 TeX、Markdown 或 TXT 文本。");return}
 const text=await file.text(),lines=text.split(/\r?\n/),seen=new Set(),checks=[];
 for(const n of D.nodes){
    if(n.kind!=="label"||n.hidden)continue;
    const tokens=labelValue(n).match(/\b[A-Z][A-Z0-9]{2,}\b|\b\d{1,3}(?:,\d{3})+\b|\b\d{3,}\b/g)||[];
    for(const key of tokens){
      if(seen.has(key)||checks.length>=100)continue;seen.add(key);
      const i=lines.findIndex(line=>normalizeFigure(line).includes(normalizeFigure(key)));
      const raw=lines[i]||"",pos=Math.max(0,raw.indexOf(key));
      checks.push({name:key,mode:"mention",ids:[n.id],require:[key],location:i>=0?"第 "+(i+1)+" 行":"原文未定位",
       excerpt:raw.slice(Math.max(0,pos-42),pos+75),note:"字面匹配只能核对用词。语义、公式和因果关系需要回看原文。"})
    }
 }
 const apply=()=>{transaction(()=>D.manuscript={source:file.name,checks});tab="paper";showProps()};
 if(D.manuscript)ask("切换为字面核对？","新文本按缩写和数字建立核对表。原来的公式与箭头绑定可以通过撤销恢复。","切换",apply);else apply()
};
function publicationAction(a){
 const [,op,key]=a.split(":");
 if(a==="publish"){printMenu();return}
 if(a.startsWith("print:")){printChange(op);return}
 if(op==="overview"){openOverview();return}
 if(op==="open"){$("loadPaper").value="";$("loadPaper").click()}
 if(op==="remove")transaction(()=>{delete D.manuscript});
 if(op==="detail")paperDetail(Number(key));
 if(op==="goto"){$("dialog").close();reveal(key)}
}
function printMenu(){
 const has=!!D.publication;
 const stats=printReading();
 const label=has?"此图包含单、双栏两套位置约束。切换会移动板块、重排分支并更新跨区连线。":"尝试按连线与分组自动换行。结构不适合换行时可等比调整，并检查字号提示。";
 panelWide("投稿排版",'<div class="paperReading"><b>'+h(stats.mm)+' mm</b><span>正文中位数 '+h(stats.med)+' pt　最小文字 '+h(stats.min)+' pt</span></div>'+
 note(label)+reviewButton()+"<div class='gridmenu'>"+popButton("print:single","单栏 · 85 mm","按窄版重新布局","PanelRight")+popButton("print:wide","双栏 · 180 mm","按通栏布局","Columns2")+"</div>"+
 '<div class="separator"></div><b>指定实际印刷宽度</b><div class="row flush" style="margin-top:8px"><input type="number" id="mm" min="30" max="480" step=".1" value="'+stats.mm+'" style="max-width:135px">mm<span class="push"></span>'+
 elbutton("print:fit","Scaling","等比缩放","","outline")+'</div>'+
 note("85 和 180 mm 是可调整的常用示例。请以目标期刊模板为准。小于 6 pt 时，检查栏会提醒你放大复核。")+
 (has?"":popButton("print:restore","恢复自动换行前的布局","保留文字和配色的后续调整","History"))+
 popButton("print:actual","按印刷比例预览","按浏览器的 CSS 物理单位显示，实际屏幕尺寸可能有偏差","Scan"))
}
function printReading(){
 let sz=[],reg=[];
 for(const n of D.nodes)if(!n.hidden&&n.kind==="label"){
    const parts=geom(n.id).parts;
    for(const p of parts)sz.push(p.size);
    reg.push(getsize(D,n.size??"body"))
 }
 reg.sort((a,b)=>a-b);
 return {med:reg.length?reg[Math.floor(reg.length/2)].toFixed(1):"—",min:sz.length?Math.min(...sz).toFixed(1):"—",mm:(D.width*25.4/72).toFixed(1)}
}
function setProfile(mode,mm){
 const profile=D.publication,start=profile.at,end=mode==="single"?1:0;
 if(start!==end){
    const extra=D.height-profile.heights[start]*D.width/profile.widths[start];
    if(Math.abs(extra)>.4)throw Error("画布已扩展。请在独立版本中安排新增组件，再切换版式。");
    if(Math.abs(D.width-profile.widths[start])>.0005)scalePaper(profile.widths[start]*25.4/72);
    for(const [id,fields] of Object.entries(profile.fields)){
      const n=active(id);if(!n)continue;
      for(const [k,pair] of Object.entries(fields)){
        const prev=pair[start],next=pair[end];
        if(typeof prev==="number"&&typeof next==="number"&&typeof n[k]==="number"){
          n[k]=roundPt(next+n[k]-prev);continue
        }
        if((k==="a"||k==="b")&&owner(n[k])!==owner(prev))continue;
        if(next===null)delete n[k];else n[k]=copy(next)
      }
    }
    D.width=profile.widths[end];D.height=profile.heights[end];profile.at=end
 }
 if(Math.abs(D.width-mm*72/25.4)>.0004)scalePaper(mm)
}
function autoSingle(mm){
 const ks=roots(D.nodes.filter(n=>!n.hidden&&n.kind!=="link").map(n=>n.id));
 if(!ks.length)throw Error("没有可排版的内容。");
 const target=roundPt(mm*72/25.4);
 const source={width:D.width,height:D.height,target,changes:{}};
 if(Math.abs(target-D.width)<.001)return;
 const scaleOnly=()=>{
   scalePaper(mm);source.scaled=true;source.placedHeight=D.height;D.autoPlan=source
 };
 if(D.width<=target*1.02||ks.length===1){scaleOnly();return}
 const groups=ks.map(id=>{
    const g=geom(id),r=getRect(frameBounds(id));
    return {id,...r,anchor:g.y,above:g.y-r.y+r.h/2,below:r.y+r.h/2-g.y}
 }).sort((a,b)=>a.anchor-b.anchor);
 const linked=new Set(),fixedPairs=new Set(),root=new Map();
 for(const id of ks)for(const k of childrenOf([id]))root.set(k,id);
 for(const e of D.nodes)if(!e.hidden&&e.kind==="link"){
    const a=root.get(owner(e.a)),b=root.get(owner(e.b));
    linked.add(a);linked.add(b);
    if(e.a.includes("--")||e.b.includes("--"))fixedPairs.add([a,b].sort().join("/"))
 }
 if(groups.some(g=>g.w>target-14||active(g.id).kind==="path"||active(g.id).align_to)||
   D.nodes.some(n=>!n.hidden&&!n.parent&&n.locked&&n.kind!=="link")){
   if(Number(printReading().min)*target/D.width>=6.25){scaleOnly();return}
   throw Error("有过宽、锁定或跨组约束的对象。请先合并相关模块，或指定宽度等比缩放并核对字号。")
 }
 // Keep horizontal bands, headings and matrix cell correspondences intact.
 const bands=[];
 for(const g of groups){
   const header=active(g.id).kind==="label"&&!linked.has(g.id)&&Math.abs(g.x-D.width/2)<D.width*.18;
   const b=bands.at(-1);
   if(!b||header||b.header||g.anchor-b[0].anchor>Math.min(14,Math.max(4,(g.h+b[0].h)*.21))){
      const row=[g];row.header=header;bands.push(row)
   }else b.push(g)
 }
 const rows=[],pad=12;
 for(const band of bands){
   band.sort((a,b)=>a.x-b.x);
   let row=[],used=0;
   for(const item of band){
      if(row.length&&used+pad+item.w>target-14){
         if(row.some(other=>fixedPairs.has([item.id,other.id].sort().join("/"))))throw Error("单格对应关系不能拆到两行。请为这两块准备窄版或等比缩放。");
         rows.push(row);row=[];used=0
      }
      used+=item.w+(row.length?pad:0);row.push(item)
   }
   if(row.length)rows.push(row)
 }
 const before=new Map(D.nodes.map(n=>[n.id,copy(n)]));
 let y=6;
 const placement=new Map();
 for(const [i,row] of rows.entries()){
   const above=Math.max(...row.map(g=>g.above)),below=Math.max(...row.map(g=>g.below));
   const content=row.reduce((s,g)=>s+g.w,0);
   const gap=Math.min(27,(target-content-14)/Math.max(1,row.length-1));
   let x=(target-content-gap*(row.length-1))/2;
   for(const [j,g] of row.entries()){
     const dx=x+g.w/2-g.x,dy=y+above-g.anchor;
     shiftGroup(active(g.id),dx,dy);
     placement.set(g.id,{i,j,dx,dy,len:row.length,end:y+above+below});
     x+=g.w+gap
   }
   y+=above+below+17
 }
 D.width=target;D.height=roundPt(y-11);
 const scene=render_model(D,fonts);
 for(const e of D.nodes)if(e.kind==="link"&&!e.hidden){
   const from=placement.get(root.get(owner(e.a))),to=placement.get(root.get(owner(e.b)));
   if(!from||!to)continue;
   if(from.i===to.i){
      if(e.via?.length&&from===to)e.via=e.via.map(([x,y])=>[roundPt(x+from.dx),roundPt(y+from.dy)]);
      else if(e.via?.length){e.route="x";delete e.via}
      continue
   }
   if(e.a.includes("--")||e.b.includes("--"))throw Error("当前版式会拆开格子间的对应关系，请将相连的矩阵组合。");
   const down=from.i<to.i;
   const idA=owner(e.a),idB=owner(e.b);
   if(down&&from.j===from.len-1&&to.j===0&&to.i===from.i+1&&from.len+to.len>2){
      const left=1.7,right=target-1.7,middle=roundPt(from.end+8.5);
      e.a=idA+".e";e.b=idB+".w";e.route="direct";e.gap=1.2;
      e.via=[[right,scene.groups[idA].y],[right,middle],[left,middle],[left,scene.groups[idB].y]]
   }else{
      e.a=idA+(down?".s":".n");e.b=idB+(down?".n":".s");e.route="y";delete e.via
   }
   delete e.a_offset;delete e.b_offset
 }
 drawArt();improveWires(ks);
 for(const n of D.nodes){
   const first=before.get(n.id),coords={};
   for(const k of ["x","y","a","b","route","a_offset","b_offset","gap","via"]){
     if(JSON.stringify(first[k])!==JSON.stringify(n[k]))coords[k]=[first[k]??null,n[k]??null]
   }
   if(Object.keys(coords).length)source.changes[n.id]=coords
 }
 source.placedHeight=D.height;D.autoPlan=source
}
function restoreFlow(){
 const plan=D.autoPlan;if(!plan)return false;
 if(Math.abs(plan.placedHeight*D.width/plan.target-D.height)>.4)throw Error("画布已扩展。请先把新增组件安排到原稿范围，再恢复版式。");
 if(plan.scaled||Math.abs(D.width-plan.target)>.001)scalePaper((plan.scaled?plan.width:plan.target)*25.4/72);
 for(const [id,fields] of Object.entries(plan.changes)){
    const n=active(id);if(!n)continue;
    for(const [key,[old,placed]] of Object.entries(fields)){
       if((key==="x"||key==="y")&&typeof n[key]==="number"&&typeof old==="number"){
          n[key]=roundPt(old+n[key]-placed);continue
       }
       if(JSON.stringify(n[key]??null)!==JSON.stringify(placed))continue;
       if(old===null)delete n[key];else n[key]=copy(old)
    }
 }
 D.width=plan.width;D.height=plan.height;delete D.autoPlan;return true
}
function printChange(op){
 const manual=Number($("mm")?.value);
 if(op==="fit"&&!(manual>=30&&manual<=480)){toast("宽度范围 30 到 480 mm。");return}
 $("dialog").close();
 if(op==="actual"){fit(zoomLevel*(96/72)/ratio);return}
 const mm=op==="single"?85:op==="wide"?180:manual;
 const result=commitPlan(()=>{
   if(op==="fit"){scalePaper(mm);return}
   if(op==="restore"){if(!restoreFlow())throw Error("当前没有自动换行记录。");return}
   if(D.publication)setProfile(op,mm);
   else if(op==="single"){if(!D.autoPlan)autoSingle(mm);else if(Math.abs(D.width-mm*72/25.4)>.001)scalePaper(mm)}
   else{restoreFlow();scalePaper(mm)}
 },"已更新投稿版式");
 if(result){
   fit(1);
   const s=printReading();statusAI("印刷宽度 "+s.mm+" mm · 正文中位数 "+s.med+" pt · 最小 "+s.min+" pt"+(issues.length?" · "+issues.length+" 处待查":""),issues.length?"error":"good")
 }
}
