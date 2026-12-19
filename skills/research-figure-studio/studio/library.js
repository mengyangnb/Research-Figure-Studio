// Each library entry is composed of native figure objects. No bitmap diagrams.
const kits=[
 ["section","局部响应","逐格编辑的透视张量",80,64],
 ["profile","点云部件","同一视角与局部取样",98,79],
 ["shear","斜投影面","可追踪的区域和空位",95,64],
 ["tensor","特征张量","叠层、格距与下标",103,64],
 ["block","Transformer","注意力、前馈与残差",172,70],
 ["cloud","点云示意","独立点与局部邻域",100,74],
 ["attention","注意力矩阵","可改行列与单格",105,70],
 ["encoder","编码与解码","特征压缩和还原",164,63],
 ["fusion","双流融合","两路输入与汇合",152,76],
 ["residual","残差计算","观测、预测和残差",157,65],
 ["prototypes","原型检索","查询与参考库",152,74],
 ["sample","采样与均值","对所选行逐列求均值",174,76],
 ["paired","双向预测","并列源、预测、观测与误差",175,80],
 ["gating","特征门控","上下文权重调节特征",179,83]
];
const materialsIndex=new Map(DL_MATERIALS.items.map(t=>[t.key,t])),toneOpen=new Set();
kits.push(...DL_MATERIALS.items.map(t=>[t.key,t.title,t.detail,t.node.w,t.node.h]));
function makeKit(key,base){
 const [,title,,w,h]=kits.find(v=>v[0]===key);
 const entry=materialsIndex.get(key);
 if(entry){
   const root=Object.assign(copy(entry.node),{id:base,x:w/2,y:h/2});
   return {nodes:[root],root}
 }
 const blue="#6D9DC1",dark="#214E67",green="#68B1A2",mint="#D2EAE3",warm="#D88A44",shade="#C9D6DD",violet="#9786B7",ink="#294151";
 const nodes=[],ids=k=>base+"_"+k;
 const root={id:base,kind:"rect",x:w/2,y:h/2,w,h,fill:"",alias:title,frameGroup:true,libraryType:key};
 nodes.push(root);
 function add(k,kind,x,y,d){
   nodes.push({id:ids(k),kind,x:x-w/2,y:y-h/2,parent:base,...d})
 }
 function grid(k,x,y,ww,hh,cols,rows,fill=blue,o={}){add(k,"grid",x,y,{w:ww,h:hh,cols,rows,fill,gap:.52,...o})}
 function rect(k,x,y,ww,hh,fill,o={}){add(k,"rect",x,y,{w:ww,h:hh,fill,...o})}
 function dot(k,x,y,d,fill,o={}){add(k,"dot",x,y,{w:d,h:d,fill,...o})}
 function label(k,x,y,text,z=8.3,o={}){add(k,"label",x,y,{text,size:z,...o})}
 function wire(k,a,b,route="direct",o={}){
    nodes.push({id:ids(k),kind:"link",a:ids(a),b:ids(b),stroke:ink,route,gap:1.5,lw:.74,arrow:3,...o})
 }
 function sum(k,x,y){dot(k,x,y,11,"#FFFFFF",{stroke:ink,lw:.82});label(k+"_plus",x,y,"+",10.4)}
 function arrow(k,points,o={}){add(k,"path",0,0,{points,stroke:ink,lw:.75,arrow:3,...o})}
 if(Object.hasOwn(ART_KITS,key)){
   add("drawing","vector",w/2,h/2,copy(ART_KITS[key]))
 }else if(key==="tensor"){
   grid("tensor",48,24,45,30,7,5,blue,{layers:4,back:"#BCDAEA",step:3.1,shadow:shade,stroke:dark,lw:.45});
   label("name",51.5,52,"Features *F*_{i}",9)
 }else if(key==="block"){
   rect("attn",42,34,53,26,mint);rect("ffn",117,34,37,26,"#E3DEEF");
   label("attn_name",42,34,"Multi-Head\nAttention",8.1,{bold:true});label("ffn_name",117,34,"FFN",8.25,{bold:true});
   sum("sum1",83,34);sum("sum2",150,34);
   wire("a_to_plus","attn.e","sum1.w");wire("sum_to_ffn","sum1.e","ffn.w");wire("f_to_plus","ffn.e","sum2.w");
   arrow("input",[[1,34],[14,34]]);arrow("skip1",[[7,34],[7,8],[83,8],[83,27]]);
   arrow("output",[[157,34],[171,34]]);arrow("skip2",[[93,34],[93,8],[150,8],[150,27]]);
   label("name",86,58,"Transformer block",8.6)
 }else if(key==="cloud"){
   const vertices=[];
   for(let j=0;j<8;j++)for(let i=0;i<14;i++){
      const a=i/14*2*Math.PI+j*.17,b=(j+1)/9*Math.PI;
      const dx=Math.cos(a)*Math.sin(b),dy=Math.sin(a)*Math.sin(b),dz=Math.cos(b);
      const x=50+dx*31+dy*9,y=28+dz*19+dy*8;
      vertices.push([x,y,dy])
   }
   vertices.sort((a,b)=>a[2]-b[2]);
   vertices.forEach(([x,y,z],i)=>dot("p_"+i,x,y,1.72+z*.75,(x-61)**2+(y-24)**2<65?warm:z>.4?dark:z>0?blue:"#A7C8DF",{samplePoint:true}));
   dot("region",61,24,18,"",{stroke:warm,lw:.72});
   label("name",50,63,"Point cloud *P*",8.7)
 }else if(key==="attention"){
   const ramp=["#EBF1F8","#D6E4F2","#AFCDE2","#80B0CF","#4D88B2","#245575"],cells={};
   for(let r=1;r<=7;r++)for(let c=1;c<=7;c++)cells["r"+r+"c"+c]=r===c?ramp[5]:ramp[Math.min(4,Math.max(0,3-Math.abs(r-c)+(c*3+r*5)%3))];
   grid("weights",52,27,45,45,7,7,blue,{cells});
   label("name",52,60,"Attention *A*_{ij}",8.8)
 }else if(key==="encoder"){
   grid("input",14,26,21,31,4,6,blue);
   add("encoder","encoder",47,26,{w:27,h:39,flip:true,fill:"#B4D8E8",stroke:"#6293AE",lw:.65});
   grid("hidden",82,26,16,15,3,3,violet);
   add("decoder","encoder",117,26,{w:27,h:39,fill:mint,stroke:"#609E92",lw:.65});
   grid("output",150,26,21,31,4,6,green);
   wire("in","input.e","encoder.w");wire("encode","encoder.e","hidden.w");wire("decode","hidden.e","decoder.w");wire("out","decoder.e","output.w");
   label("enc_name",47,54,"Encoder",8.3);label("dec_name",117,54,"Decoder",8.3)
 }else if(key==="fusion"){
   grid("appearance",24,18,26,18,5,3,blue,{shadow:shade});grid("geometry",24,56,26,18,5,3,green,{shadow:shade});
   sum("plus",78,37);
   grid("fused",125,37,31,22,5,4,violet,{shadow:shade});
   wire("in_rgb","appearance.e","plus.n","hv");wire("in_depth","geometry.e","plus.s","hv");wire("out","plus.e","fused.w");
   label("name",125,60,"Fused *F*",8.5)
 }else if(key==="residual"){
   for(const [k,name,x,c] of [["observed","Observed *X*",24,blue],["prediction","Prediction *Y*",78.5,green],["residual","Residual *E*",133,violet]]){
     grid(k,x,23,29,29,5,5,c,{shadow:shade});label(k+"_name",x,52,name,8.15)
   }
   label("minus",51,23,"−",13.2);label("equals",106,23,"=",13.2)
 }else if(key==="prototypes"){
   grid("query",21,33,27,19,5,3,blue);
   rect("bank",77,33,41,55,"#EDF2F6");
   for(let i=0;i<4;i++)grid("proto"+i,77,15+12*i,29,7,6,1,i===2?warm:green);
   grid("result",132,39,27,7,6,1,warm);
   wire("search","query.e","bank.w");wire("retrieve","proto2.e","result.w");
   label("q",21,65,"Query",8.2);label("k",77,68,"Prototypes",8.2);label("r",132,65,"Match",8.2)
 }else if(key==="paired"){
   for(const [i,y,src,dst,first,last] of [[1,27,"A","B",blue,green],[2,64,"B","A",green,blue]]){
     const k=String(i);
     grid("source"+k,15,y,16,10,3,2,first);
     label("sourceName"+k,15,y-12,"*F*_{"+src+"}",9);
     rect("net"+k,51,y,35,15,"#DCECF4");
     label("map"+k,51,y,"*M*_{"+src+"→"+dst+"}",9.45);
     grid("pred"+k,87,y,16,10,3,2,last,{shadow:shade});
     dot("compare"+k,117,y,12,"#FFFFFF",{stroke:ink,lw:.8});label("d"+k,117,y,"*d*",10);
     label("target"+k,117,y-17,"*F*_{"+dst+"}",9);
     label("res"+k,152,y,"*D*_{"+src+"→"+dst+"}",9.5);
     wire("to_net"+k,"source"+k+".e","net"+k+".w");wire("to_pred"+k,"net"+k+".e","pred"+k+".w");
     wire("score"+k,"pred"+k+".e","compare"+k+".w","direct",{gap:[2.4,1.3]});
     wire("target_in"+k,"target"+k+".s","compare"+k+".n","direct",{gap:1,arrow:2.8});
     wire("result"+k,"compare"+k+".e","res"+k+".w")
   }
 }else if(key==="gating"){
   label("raw",10,41,"*X*",10.6);dot("branch",24,41,2.2,ink);
   wire("split","raw.e","branch.c","direct",{arrow:0});
   rect("local",59,19,46,20,"#DAECF6");label("localName",59,19,"Features",8.45);
   rect("global",59,63,46,20,mint);label("globalName",59,63,"Context",8.45);
   wire("localInput","branch.c","local.w","vh");wire("globalInput","branch.c","global.w","vh");
   dot("apply",116,19,13,"#FFFFFF",{stroke:ink,lw:.8});label("product",116,19,"×",11);
   rect("gate",116,45,30,13,"#F1D9B6");label("gateName",116,45,"Gate",8.5);
   dot("tap",116,63,2.2,ink);label("score",155,63,"State *h*",8.6);
   label("map",155,19,"Output *Y*",8.6);
   wire("to_map","local.e","apply.w");wire("to_gate","tap.c","gate.s");
   wire("to_score","global.e","tap.c","direct",{arrow:0});
   wire("gate_input","gate.n","apply.s");wire("score_out","tap.c","score.w");wire("map_out","apply.e","map.w")
 }else if(key==="sample"){
   grid("input",22,32,31,48,5,6,blue,{selected:[2,5],highlight:warm});
   grid("picked",74,32,27,16,5,2,warm);
   wire("a","input--r2c5.e","picked--r1c1.w","x",{stroke:"#A96229"});
   wire("b","input--r5c5.e","picked--r2c1.w","x",{stroke:"#A96229"});
   rect("fit",137,32,56,26,mint);wire("learn","picked.e","fit.w");
   label("action",137,32,"Mean",9.3,{bold:true});
   label("all",22,66,"All rows",8.3);label("sub",74,66,"Sample",8.3);label("shared",137,66,"Mean *z*",8.3)
 }
 return {nodes,root}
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
