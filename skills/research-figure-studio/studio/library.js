// Python and the browser share the same native kit definitions.
const kits=BASIC_KITS.map(x=>x.meta),materialsIndex=new Map(DL_MATERIALS.items.map(t=>[t.key,t])),toneOpen=new Set();
kits.push(...DL_MATERIALS.items.map(t=>[t.key,t.title,t.detail,t.node.w,t.node.h]));
function makeKit(key,base){
 const [,title,,w,h]=kits.find(v=>v[0]===key);
 const entry=materialsIndex.get(key);
 if(entry){
   const root=Object.assign(copy(entry.node),{id:base,x:w/2,y:h/2});
   return {nodes:[root],root}
 }
 const nodes=copy(BASIC_KITS.find(t=>t.meta[0]===key).nodes);
 for(const node of nodes)for(const attr of ["id","parent","a","b"])if(node[attr])node[attr]=base+node[attr].slice(4);
 return {nodes,root:nodes[0]}
}
function kitPreview(name){
 const {nodes,root}=makeKit(name,"pv_"+name);
 const d={...D,width:root.w,height:root.h,nodes};
 const scene=render_model(d,fonts);
 const artText=nodes.map(n=>group_svg(scene.groups[n.id],fonts,images,true)).join("");
 return `<svg class="kitPreview" viewBox="-1.5 -1.5 ${root.w+3} ${root.h+3}" stroke-linejoin="round">${artText}</svg>`
}
function materialsPanel(start=""){
 const rows=kits.map(([key,title,detail])=>materialsIndex.get(key)||{key,title,detail,group:"基础组件",pages:[],tags:""});
 const groups=[...new Set(rows.map(b=>b.group))];
 let filter="";
 panelWide("科研组件库",`<div id="materialPanel">
   <div class="kitTop"><input type="search" id="kitSearch" placeholder="搜名称、关键词或模板页码，例如 Swin、卷积、52" autocomplete="off" aria-label="搜索科研组件">
    <span class="push"></span><span id="kitCount" aria-live="polite"></span></div>
   <div class="kitFilters">${["",...groups].map(t=>`<button type="button" data-filter="${h(t)}" aria-pressed="${!t}">${h(t||"全部")}</button>`).join("")}</div>
   <div class="kits" id="kitResults"></div>
   <div class="kitMode row flush"><span>插入到</span><select id="kitMode" aria-label="放置方式"><option value="space">自动寻找空位</option><option value="click">下一次点击的位置</option></select><span class="push"></span><span class="kitHelp">双击改局部。原页码见角标。图形为示意。</span></div>
 </div>`);
 const input=$("kitSearch"),results=$("kitResults");
 input.value=start;
 function tidy(s){return s.toLowerCase().replace(/×/g,"x").replace(/[\s_\-#]+/g,"")}
 function render(){
    const raw=input.value.trim(),terms=raw.split(/\s+/).map(tidy);
    const selected=rows.filter(t=>{
      if(filter&&filter!==t.group)return false;
      const target=tidy([t.title,t.key,t.detail,t.tags,t.group].join(" "));
      return terms.every(w=>/^\d+$/.test(w)?t.pages.includes(+w):target.includes(w))
    });
    if(raw)selected.sort((a,b)=>Number(b.key===raw)-Number(a.key===raw));
    $("kitCount").textContent=selected.length+" 项";
    results.innerHTML=selected.map(t=>`<button data-act="kit:${h(t.key)}" class="kit" title="${h(t.title)} · ${h(t.key)}${t.pages.length?" · 模板第 "+t.pages.join("、")+" 页":""}">
       <span class="kitSource">${t.pages.length?"P"+t.pages.map(i=>String(i).padStart(2,"0")).join(" · "):"基础"}</span>
       ${kitPreview(t.key)}<b>${h(t.title)}</b><small>${h(t.detail)}</small></button>`).join("") ||
       '<p class="kitEmpty">'+(tidy(raw)==="53"?"第 53 页是色卡。选择对象，在右侧颜色下方展开「模板色卡」。":"没有匹配项。可尝试中文、英文或更短的关键词。")+'</p>';
    results.scrollTop=0
 }
 $("materialPanel").querySelector(".kitFilters").onclick=e=>{
   const b=e.target.closest("button");if(!b)return;
   filter=b.dataset.filter;
   for(const f of all(".kitFilters button"))f.setAttribute("aria-pressed",String(f===b));
   render()
 };
 input.oninput=render;
 input.onkeydown=e=>{
   if(e.key!=="Enter"||e.isComposing||results.childElementCount!==1)return;
   // Closing the picker returns focus to its opener. Consume this keystroke here.
   e.preventDefault();
   e.stopPropagation();
   results.querySelector("button")?.click()
 };
 render();input.focus();input.select()
}
function openMaterialLink(){
 const m=/^#(?:material|page)=([A-Za-z0-9_-]{1,40})$/.exec(location.hash);
 if(m&&(materialsIndex.has(m[1])||/^\d+$/.test(m[1])))materialsPanel(m[1])
}
function templateTones(key,v){
 const id="tone-"+key;
 return `<details class="plateTones" data-tones="${h(id)}" ${toneOpen.has(id)?"open":""}><summary>模板色卡<span>8 组 · 第 53 页</span></summary>${DL_MATERIALS.palettes.map(p=>
   `<div class="toneGroup"><span>${h(p.name)}</span><div>${p.colors.map(c=>`<button type="button" data-quick="${h(key)}" data-value="${c}" style="background:${c}" title="${c}" aria-label="${h(p.name)} ${c}" class="tone ${c===v.toUpperCase()?"selected":""}"></button>`).join("")}</div></div>`).join("")}</details>`
}
document.addEventListener("toggle",e=>{
 const b=e.target;if(!b?.dataset?.tones||!b.isConnected)return;
 if(b.open)toneOpen.add(b.dataset.tones);else toneOpen.delete(b.dataset.tones)
},true);
let dropKit="";
function libraryAction(a){
 if(a==="library"){materialsPanel();return}
 const id=a.split(":")[1],drop=$("kitMode").value==="click";$("dialog").close();
 if(drop){setTool("select");dropKit=id;stage.style.cursor="crosshair";$("status").textContent="单击空位插入组件 · Esc 取消";return}
 insertKit(id)
}
function insertKit(id,p=null){
 const key=newId("kit_"+id+"_"),result=makeKit(id,key),{nodes,root}=result,w=root.w,ht=root.h;
 if(D.width<w+8){toast("画布过窄，请先增大印刷宽度。");return}
 let target=p&&[Math.max(w/2+3,Math.min(D.width-w/2-3,p[0])),Math.max(ht/2+3,p[1])];
 if(!target){
   const blocks=D.nodes.filter(n=>!n.hidden).map(d=>box(d.id));
   function free(x,y){return !blocks.some(b=>x-w/2-4<b[2]&&x+w/2+4>b[0]&&y-ht/2-4<b[3]&&y+ht/2+4>b[1])}
   if(free(D.width/2,D.height/2)&&D.height>=ht+8)target=[D.width/2,D.height/2];
   for(let y=ht/2+6;y<=D.height-ht/2-5&&!target;y+=5)for(let x=w/2+7;x<=D.width-w/2-5;x+=5)if(free(x,y)){target=[x,y];break}
   if(!target)target=[D.width/2,D.height+ht/2+7]
 }
 root.x=roundPt(target[0]);root.y=roundPt(target[1]);
 commitPlan(()=>{
   D.height=Math.max(D.height,roundPt(root.y+ht/2+6));D.nodes.push(...nodes);
   sel=[key];part="";pendingLink=null;
 },"已插入"+root.alias+(root.kind==="vector"?" · 双击可编辑单个图元":" · 按住 Alt 可选择内部对象"));
 if(active(key))reveal(key)
}
