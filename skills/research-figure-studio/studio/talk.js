// Group by directed dependencies when the author has not provided a teaching order.
// Edges appear only once both endpoints are present. Keep the original SVG z-order.
function talkDefault(){
 const nodes=D.nodes.filter(n=>!n.hidden),links=nodes.filter(n=>n.kind==="link");
 const root=n=>{let p=n,trail=new Set();while(active(p.parent)&&!active(p.parent).hidden&&!trail.has(p.id)){trail.add(p.id);p=active(p.parent)}return p.id};
 const keys=nodes.filter(n=>n.kind!=="link"&&root(n)===n.id);
 if(!keys.length)return [];
 const top=new Map(nodes.map(n=>[n.id,root(n)])),order=new Map(keys.map(n=>[n.id,0])),inputs=new Map(),outgoing=new Map();
 for(const edge of links){
    const a=top.get(owner(edge.a)),b=top.get(owner(edge.b));
    if(!a||!b||a===b||!(Number(edge.arrow??3.4)>0)||!order.has(a)||!order.has(b))continue;
    if(!inputs.has(b))inputs.set(b,new Set());inputs.get(b).add(a);
    if(!outgoing.has(a))outgoing.set(a,new Set());outgoing.get(a).add(b)
 }
 const pending=keys.map(n=>n.id).filter(k=>!inputs.has(k)),done=new Set();
 for(let i=0;i<pending.length;i++){
   const k=pending[i];done.add(k);
   for(const to of outgoing.get(k)||[]){
     order.set(to,Math.max(order.get(to),order.get(k)+1));
     if([...inputs.get(to)].every(v=>done.has(v)))pending.push(to)
   }
 }
 const max=Math.max(...pending.map(k=>order.get(k)),0);
 const content=keys.filter(n=>!["label","path"].includes(n.kind));
 const count=max?Math.min(6,max+1):Math.min(4,Math.max(1,content.length||keys.length));
 const steps=Array.from({length:count},()=>({title:"",note:"",ids:[]}));
 const anchors=keys.filter(n=>done.has(n.id)&&(inputs.has(n.id)||outgoing.has(n.id)));
 for(const n of keys){
    let slot=Math.max(0,Math.min(count-1,Math.floor(geom(n.id).x/D.width*count)));
    if(max&&anchors.length){
       let target=n;
       if(!anchors.includes(n)){
          const cost=d=>Math.hypot(geom(d.id).x-geom(n.id).x,(geom(d.id).y-geom(n.id).y)*.55);
          target=anchors.reduce((a,b)=>cost(a)<cost(b)?a:b)
       }
       slot=Math.min(count-1,Math.floor(order.get(target.id)*count/(max+1)))
    }
    if(n.kind==="label"&&n.bold&&geom(n.id).y<D.height*.1&&Math.abs(geom(n.id).x-D.width/2)<D.width*.12)slot=0;
    steps[slot].ids.push(n.id)
 }
 const nonempty=steps.filter(s=>s.ids.length);
 for(const [i,s] of nonempty.entries()){
   const main=s.ids.map(active).find(n=>n.kind==="label"&&n.bold)||s.ids.map(active).find(n=>n.alias);
   s.title=(main?titleOf(main):"步骤 "+(i+1)).slice(0,90)
 }
 return nonempty
}
function talkOrder(steps){
 const index=new Map();
 for(const [t,step] of steps.entries())for(const id of step.ids)if(active(id)&&!active(id).hidden)index.set(id,t);
 const last=steps.length-1,allNodes=D.nodes.filter(n=>!n.hidden);
 function when(n,seen){
   if(index.has(n.id))return index.get(n.id);
   if(!active(n.parent)||seen.has(n.id))return last;
   seen.add(n.id);return when(active(n.parent),seen)
 }
 for(const n of allNodes)if(n.kind!=="link")index.set(n.id,when(n,new Set()));
 for(const n of allNodes)if(n.kind==="link")index.set(n.id,Math.max(index.get(owner(n.a))??last,index.get(owner(n.b))??last,index.get(n.id)??0));
 return index
}
function talkSvg(steps,preview){
 const order=talkOrder(steps);
 const out=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 '+num(D.width)+' '+num(D.height)+'" style="font-kerning:none;font-variant-ligatures:none" stroke-linejoin="round">'];
 for(const n of D.nodes){
   if(n.hidden)continue;
   let markup=group_svg(geom(n.id),fonts,images,true);
   // Remove project-local IDs. Steps only depend on numeric stage membership.
   markup=markup.replace(/ id="[^"]*"/g,"").replace("<g>",'<g data-beat="'+order.get(n.id)+'"'+(preview?' data-owner="'+h(n.id)+'"':'')+(n.kind==="link"?' class="talkWire"':'')+'>');
   out.push(markup)
 }
 return out.join("")+"</svg>"
}
function showBeat(root,i){
 const reduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
 for(const g of root.querySelectorAll("g[data-beat]")){
   const t=Number(g.dataset.beat),on=t<=i;
   const fresh=on&&t===i;
   g.style.visibility=on?"visible":"hidden";
   g.getAnimations({subtree:true}).forEach(anim=>anim.cancel());
   if(!fresh||reduced)continue;
   const wire=g.classList.contains("talkWire"),line=wire&&g.querySelector("polyline");
   if(line&&!line.hasAttribute("stroke-dasharray")){
     const length=line.getTotalLength();
     if(length>0){
       line.getAnimations().forEach(anim=>anim.cancel());
       line.animate([{strokeDasharray:length+" "+length,strokeDashoffset:length},{strokeDasharray:length+" "+length,strokeDashoffset:0}],{duration:470,easing:"ease-in-out"});
       const tip=g.querySelector("polygon");if(tip)tip.animate([{opacity:0,offset:0},{opacity:0,offset:.76},{opacity:1,offset:1}],{duration:470})
     }
   }else g.animate([{opacity:0},{opacity:1}],{duration:270})
 }
}
function playTalk(steps,faces){
 const get=id=>document.getElementById(id);
 if(window.DecompressionStream&&window.FontFace)for(const [key,raw] of Object.entries(faces)){
    const stream=new Blob([Uint8Array.from(atob(raw),v=>v.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream("deflate"));
    new Response(stream).arrayBuffer().then(buf=>new FontFace("Studio"+key,buf,{weight:["1","3"].includes(key.slice(-1))?"700":"400",style:["2","3"].includes(key.slice(-1))?"italic":"normal"}).load()).then(f=>document.fonts.add(f)).catch(()=>{})
 }
 let at=0,timer=0;
 function draw(i){
  at=Math.min(steps.length-1,Math.max(0,i));
  get("count").textContent=String(at+1).padStart(2,"0")+" / "+String(steps.length).padStart(2,"0");
  get("title").textContent=steps[at].title;get("body").textContent=steps[at].note;
  get("prev").disabled=at===0;get("next").textContent=at===steps.length-1?"重播":"下一步";
  get("guide").style.width=((at+1)*100/steps.length)+"%";showBeat(get("diagram"),at)
 }
 function stop(){clearInterval(timer);timer=0;get("auto").textContent="自动播放"}
 function jump(i){stop();draw(i)}
 get("next").onclick=()=>jump((at+1)%steps.length);get("prev").onclick=()=>jump(at-1);
 get("auto").onclick=()=>{
   if(timer){stop();return}
   if(at===steps.length-1)draw(0);
   get("auto").textContent="暂停";
   timer=setInterval(()=>{if(at<steps.length-1)draw(at+1);if(at===steps.length-1)stop()},4200)
 };
 get("full").onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{get("full").textContent="请使用浏览器全屏"}};
 document.onkeydown=e=>{
   if(e.altKey||e.ctrlKey||e.metaKey)return;
   if(["ArrowRight","PageDown"," "].includes(e.key)){e.preventDefault();get("next").click()}
   if(["ArrowLeft","PageUp"].includes(e.key))jump(at-1);
   if(e.key==="Home")jump(0);if(e.key==="End")jump(steps.length-1)
 };draw(0)
}
function talkFile(steps){
 const faces={};for(const n of D.nodes)if(n.kind==="label"&&!n.hidden)for(const p of geom(n.id).parts)faces[p.face]=fonts[p.face].file;
 const data=steps.map(s=>({title:s.title,note:s.note}));
 return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\';img-src data:;font-src data:;style-src \'unsafe-inline\';script-src \'unsafe-inline\';base-uri \'none\'"><title>逐层讲解</title>'+
 '<style>*{box-sizing:border-box}body{margin:0;padding:3vmin 4vw;height:100dvh;display:grid;grid-template-rows:auto minmax(0,1fr) auto auto;gap:2vmin;background:white;font:clamp(13px,1.4vw,23px)/1.5 system-ui;color:#1e303b}header,footer{display:flex;align-items:center;gap:2vw}#count{color:#116859;font-weight:700;white-space:nowrap}h1{font-size:1.42em;margin:0}#diagram svg{display:block;width:100%;height:100%}#body{max-height:19vh;overflow:auto}button{border:1px solid #d1dfe1;padding:.6em 1em;border-radius:.6em;font:inherit;font-size:.78em;color:inherit;background:#fff;cursor:pointer;white-space:nowrap}button:disabled{opacity:.35}#next{background:#0b7265;color:white}#track{height:3px;background:#edf2f4;flex:1}#guide{height:100%;background:#0b7265}footer{gap:.5em}@media(max-width:550px){button{padding:.5em;font-size:12px}}</style>'+
 '<header><span id="count"></span><h1 id="title"></h1></header><div id="diagram">'+talkSvg(steps,false)+'</div><div id="body" aria-live="polite"></div><footer><button id="prev">上一步</button><div id="track"><div id="guide"></div></div><button id="auto">自动播放</button><button id="full">全屏</button><button id="next">下一步</button></footer>'+
 '<scr'+'ipt>'+showBeat.toString()+'\n('+playTalk.toString()+')('+safeData(data)+','+safeData(faces)+')<'+'/script></html>'
}
// A cross-column guide may belong only to the other print width. Keep its beat assignment.
function talkUnavailable(node,publication){
 if(!node)return true;
 if(!node.hidden)return false;
 const variant=publication?.fields?.[node.id]?.hidden;
 return !(Array.isArray(variant)&&variant[publication.at]===true&&variant[1-publication.at]===false)
}
function openTalk(){
 if(!D.nodes.some(n=>!n.hidden&&n.kind!=="link")){toast("请先画出至少一个可见对象。");return}
 const getSteps=()=>Array.isArray(D.talk)&&D.talk.length?copy(D.talk):talkDefault();
 let steps=getSteps(),at=0,picking=false;
 const back=[];
 const assigned=sel.filter(k=>active(k)&&!active(k).hidden);
 panelWide("组会讲解",'<div class="talkArea"><div><div id="talkCanvas"></div><div class="row"><button id="talkBack" class="outline">上一步</button><input type="range" min="1" id="talkRange" aria-label="讲解进度"><b id="talkPos"></b><button id="talkNext" class="outline">下一步</button></div>'+
 '<div class="row"><input id="talkTitle" aria-label="本步标题" placeholder="步骤标题" maxlength="100"></div><textarea id="talkNote" rows="2" maxlength="420" aria-label="公开讲解词" placeholder="这一步，观众应看到什么？文字随演示公开。"></textarea></div>'+
 '<section><div id="talkList"></div><div class="row"><button id="talkAdd" class="outline">加一步</button><button id="talkRemove">删除</button></div>'+
 '<div class="row"><button id="talkPick" aria-pressed="false" class="outline">点图分步</button><button id="talkRevert" disabled>撤回</button></div><p id="talkHelp" class="note" hidden>选择步骤，再点图中对象。浅色为其他步骤。连线须等两端都出现。</p>'+
 '<button class="outline full" id="talkAssign">将当前选区放到本步</button><button class="full" id="talkReset">按连线重新分步</button><div id="talkHint" role="status"></div></section></div>'+
 note("← → 翻步。自动顺序仅供排练，按论文核对训练与推理。未分配对象在末步补齐。导出演示只带可见图元、显示所需字体和讲解词。")+
 '<div class="row"><button id="talkKeep" class="outline">记住分步</button><span class="push"></span><button id="talkExport" class="primary">导出离线演示 HTML</button></div>');
 const view=$("talkCanvas"),range=$("talkRange"),name=$("talkTitle"),memo=$("talkNote"),list=$("talkList");
 let counts=[];
 function render(){
   const order=talkOrder(steps);
   counts=steps.map((_,i)=>[...order.values()].filter(v=>v===i).length);
   view.innerHTML=talkSvg(steps,true);
   list.innerHTML=steps.map((s,i)=>'<button class="talkBeat" data-jump="'+i+'"><b>'+(i+1)+'</b><span>'+h(s.title)+'</span><small>'+counts[i]+'</small></button>').join("");
   $("talkAssign").disabled=!assigned.length;
   $("talkAssign").textContent=assigned.length?"把选中 "+assigned.length+" 项放到本步":"先在画布上选中对象";
   $("talkRemove").disabled=steps.length<=1;
   $("talkAdd").disabled=steps.length>=24;
   const stale=steps.flatMap(s=>s.ids).filter(k=>talkUnavailable(active(k),D.publication));
   const empty=counts.map((n,i)=>n?0:i+1).filter(Boolean);
   $("talkHint").textContent=(stale.length?"隐藏或已删除 "+stale.length+" 项。":"")+(empty.length?"第 "+empty.join("、")+" 步为空。":"");
   range.max=steps.length;jump(at)
 }
 function jump(i){
   at=Math.max(0,Math.min(steps.length-1,i));range.value=at+1;
   $("talkPos").textContent=(at+1)+" / "+steps.length;
   $("talkBack").disabled=at===0;$("talkNext").disabled=at===steps.length-1;
   name.value=steps[at].title;memo.value=steps[at].note||"";
   for(const [j,b] of [...list.children].entries())b.setAttribute("aria-pressed",String(j===at));
   paintStep()
 }
 function paintStep(){
    $("talkPick").setAttribute("aria-pressed",String(picking));
    $("talkPick").textContent=picking?"退出点选":"点图分步";
    $("talkHelp").hidden=!picking;$("talkRevert").disabled=!back.length;
    view.classList.toggle("picking",picking);
    for(const g of view.querySelectorAll("g[data-beat]")){
      g.style.opacity=picking&&Number(g.dataset.beat)!==at?".28":"";
      if(picking){g.style.visibility="visible";g.getAnimations({subtree:true}).forEach(anim=>anim.cancel())}
    }
    if(!picking)showBeat(view,at)
 }
 function assign(keys){
   const move=members(keys,false).filter(k=>active(k)&&!active(k).hidden);
   if(!move.length)return;
   back.push(copy(steps));if(back.length>40)back.shift();
   for(const step of steps)step.ids=step.ids.filter(k=>!move.includes(k));
   steps[at].ids.push(...move);render()
 }
 $("talkPick").onclick=()=>{picking=!picking;paintStep()};
 $("talkRevert").onclick=()=>{if(back.length){steps=back.pop();render()}};
 view.onclick=e=>{
   if(!picking)return;
   const target=e.target.closest("g[data-owner]");if(!target)return;
   const key=target.dataset.owner;
   assign([key]);
   const assignedTo=talkOrder(steps).get(key);
   $("talkHelp").textContent=short(titleOf(active(key)),25)+" · 第 "+(assignedTo+1)+" 步"+(assignedTo>at?"（等待两端出现）":"。点其他图元继续分配。")
 };
 name.oninput=()=>{steps[at].title=name.value;q("span",list.children[at]).textContent=name.value};
 memo.oninput=()=>steps[at].note=memo.value;
 range.oninput=()=>jump(Number(range.value)-1);
 list.onclick=e=>{const b=e.target.closest("button[data-jump]");if(b)jump(Number(b.dataset.jump))};
 $("talkBack").onclick=()=>jump(at-1);$("talkNext").onclick=()=>jump(at+1);
 $("talkAdd").onclick=()=>{back.push(copy(steps));at++;steps.splice(at,0,{title:"新步骤",note:"",ids:[]});render();name.select()};
 $("talkRemove").onclick=()=>{
    if(steps.length<=1)return;
    back.push(copy(steps));
    const [removed]=steps.splice(at,1);at=Math.min(at,steps.length-1);steps[at].ids.push(...removed.ids);render()
 };
 $("talkReset").onclick=()=>{back.push(copy(steps));steps=talkDefault();at=0;render()};
 $("talkAssign").onclick=()=>assign(assigned);
 $("talkKeep").onclick=()=>{
   transaction(()=>D.talk=copy(steps));$("dialog").close();toast("已更新分步。保存编辑版后可继续排练。")
 };
 $("talkExport").onclick=()=>{
   if(counts.includes(0)){ $("talkHint").textContent="请先删除空步骤或为它分配对象。";return }
   if(issues.some(v=>["hidden","anchor","glyph"].includes(v.type))){$("talkHint").textContent="请先修复隐藏端点、失效连接或缺字。";return}
   download(talkFile(steps),"text/html;charset=utf-8",".talk.html");$("talkHint").textContent="已请求下载。若要保留分步，请点击「记住分步」。"
 };
 $("dialog").onkeydown=e=>{
   if(!view.isConnected||e.target.closest("input,textarea"))return;
   if(e.key==="ArrowRight")jump(at+1);if(e.key==="ArrowLeft")jump(at-1)
 };
 render()
}
