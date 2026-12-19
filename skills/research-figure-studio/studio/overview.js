// Local thumbnail review. Optional annotations stay with the authoring files only.
function overviewReport(){
 const meta=D.overview||{},list=x=>Array.isArray(x)?x.filter(k=>typeof k==="string"):[];
 const headings=list(meta.headings),outputs=list(meta.outputs);
 const declared=[...headings,...outputs,...list(meta.keep)];
 const visible=id=>active(id)&&!active(id).hidden;
 const labels=D.nodes.filter(n=>n.kind==="label"&&!n.hidden),bold=labels.filter(n=>n.bold);
 const pt=n=>Number((typeof n.size==="string"?D.sizes?.[n.size]:n.size)||D.sizes?.body||9);
 const largest=labels.reduce((a,n)=>Math.max(a,pt(n)),0);
 const fallback=bold.length?bold:labels.filter(n=>pt(n)===largest);
 const keep=new Set(declared.length?declared:fallback.map(n=>n.id));
 const notes=[],missing=new Set(declared.filter(k=>!visible(k)));
 const axis=D.publication?.at===1&&meta.singleAxis?meta.singleAxis:meta.axis;
 const groups=(Array.isArray(meta.families)?meta.families:[]).filter(g=>g&&typeof g.name==="string");
 const anchors=[];
 for(const g of groups)for(const id of list(g.ids)){
   if(visible(id))anchors.push({id,name:g.name,value:center(box(id))[axis==="y"?1:0]});
   else missing.add(id)
 }
 // Only a declared one-dimensional order has a meaningful interleaving test.
 if(["x","y"].includes(axis)&&anchors.length>1){
   anchors.sort((a,b)=>a.value-b.value);
   // Members of the same row/column should align. Only different families
   // occupying the same coordinate make a one-dimensional ordering ambiguous.
   const tied=anchors.slice(1).some((a,i)=>a.name!==anchors[i].name&&Math.abs(a.value-anchors[i].value)<.05);
   if(tied)notes.push("多个分支沿指定方向重合，请确认分组方向或改用二维排布。");
   else{
     const seen=new Set(),again=new Set();let last;
     for(const a of anchors){
       if(seen.has(a.name)&&last!==a.name)again.add(a.name);
       seen.add(a.name);last=a.name
     }
     if(again.size)notes.push("同类分支被其他组隔开 · "+[...again].join("、")+"。若按输入分组是有意的，检查对应关系是否仍清楚。")
   }
 }
 if(missing.size)notes.push("指定对象缺失或隐藏 · "+[...missing].slice(0,8).join("、"));
 const rasters=new Map();
 for(const n of D.nodes)if(n.kind==="image"&&!n.hidden){
   const pic=images[n.file];if(!pic||(!pic.rgb&&!pic.uri))continue;
   // Compare embedded RGB data with alpha, even when filenames differ.
   const key=pic.rgb?pic.w+"x"+pic.h+":"+(pic.alpha||"")+":"+pic.rgb:pic.uri;
   if(!rasters.has(key))rasters.set(key,[]);
   rasters.get(key).push(n.id)
 }
 const reused=[...rasters.values()].filter(a=>a.length>1);
 for(const ids of reused)notes.push("同一图像出现 "+ids.length+" 次 · "+ids.slice(0,4).map(i=>titleOf(active(i))).join("、")+(ids.length>4?"…":"")+"。核对样本，或在图注说明示意复用。");
 return {headings,outputs,keep,notes,reused,axis,groups,missing:[...missing]}
}
function reviewButton(){
 return elbutton("manuscript:overview","Scan","缩略审读与图注","缩小查看结构，检查输出与素材，编辑图注","outline full")
}
function overviewCount(s){
 const words=s.match(/[a-z0-9]+(?:[’'-][a-z0-9]+)*/gi)?.length||0,han=s.match(/[\u3400-\u9fff]/g)?.length||0;
 return [words?words+" 词":"",han?han+" 汉字":""].filter(Boolean).join(" · ")||"未填写"
}
function openOverview(){
 if(comparing)return;
 const r=overviewReport(),m=D.overview||{};
 const pending=paperFindings().filter(f=>f.warning);
 if(pending.length)r.notes.push("正文中仍有 "+pending.length+" 项待核对 · "+pending.slice(0,3).map(f=>f.r.name).join("、")+(pending.length>3?"…":""));
 const caption=typeof m.caption==="string"?m.caption:"";
 const hints=flow_advice(D,activeScene);
 const routes=hints.filter(v=>v[0]!=="limit");
 const entries=routes.map(([kind,a,b,x,y],i)=>'<button type="button" class="ovLink" data-routeitem="'+i+'"><span>'+(i+1)+'</span><b>'+(kind==="cross"?"交叉":"微斜")+'</b>　'+h([a,b].filter(Boolean).join(" / "))+'</button>').join("");
 const flow=entries?'<details id="routeList"><summary>查看 '+routes.length+' 处连线提示</summary><div class="ovHint">点击定位到原图。交叉和斜线可能有意保留。'+(routes.length===hints.length?"":"仅显示部分连线。")+'</div>'+entries+'</details>':"";
 const names=ids=>ids.map(k=>{
   const a=active(k);
   if(!a||a.hidden)return "缺失";
   const text=a.kind==="label"?labelValue(a):titleOf(a);
   return h(text.replace(/\s+/g," ")).replace(/\*([^*]+)\*/g,"<i>$1</i>")
     .replace(/_\{([^{}]+)\}/g,"<sub>$1</sub>").replace(/\^\{([^{}]+)\}/g,"<sup>$1</sup>")
 }).join("　/　");
 const lines=(r.headings.length?'<div><b>一级标题</b>　'+names(r.headings)+'</div>':"")+
   (r.outputs.length?'<div><b>输出</b>　'+names(r.outputs)+'</div>':"");
 panelWide("缩略审读与图注",'<div class="ovModes"><button id="ovAll" aria-pressed="true">全图</button><button id="ovKey" aria-pressed="false">只留主干文字</button><button id="ovNone" aria-pressed="false">去掉文字</button><span class="push"></span><label><input type="checkbox" id="ovGray"> 灰度</label></div>'+
   '<div id="ovPair"><div id="ovViewport"></div><div id="ovReference" hidden></div></div>'+
   '<div class="row" id="ovCompare"><input hidden id="ovFile" type="file" accept="image/png,image/jpeg"><button id="ovChoose" type="button" class="outline">同宽对照本地图</button><button id="ovRemove" type="button" hidden>移除对照</button><span id="ovStatus" role="status">PNG / JPEG，仅供本次查看</span></div>'+
   '<div class="ovRead">'+lines+
   '<div class="ovHint">缩小后还能分出并列任务吗？试着从输入顺着箭头找到每个输出。</div></div>'+
   r.notes.map(t=>'<div class="ovNotice">'+h(t)+'</div>').join("")+flow+
   '<div class="row ovCaption"><b>图注草稿</b><span class="push"></span><span id="ovCount"></span></div>'+
   '<textarea rows="3" id="ovText" aria-label="图注草稿" placeholder="用一句话说明图中最重要的机制。仅补充缩写、符号或示意范围等必要信息。"></textarea>'+
   '<div class="ovHint">图注保存在编辑版和 Python 中，投稿 PDF、SVG 只保留图面。</div>'+
   '<div class="row"><button id="ovDownload" class="outline">下载图注</button><button id="ovCommit" class="primary">应用图注</button></div>');
 const sample=art.cloneNode(true);sample.removeAttribute("id");
 for(const node of sample.querySelectorAll("[id]"))node.removeAttribute("id");
 sample.setAttribute("aria-label","结构缩览");
 sample.style.width=Math.min(528,Math.round(358*D.width/D.height))+"px";
 sample.style.aspectRatio=D.width+"/"+D.height;
 $("ovViewport").append(sample);
 for(const id of ["ovAll","ovKey","ovNone"]){
   $(id).onclick=()=>{
     for(const b of all(".ovModes button"))b.setAttribute("aria-pressed",String(b.id===id));
     for(const g of sample.children){
       const k=g.dataset.node;
       if(active(k)?.kind==="label")g.style.visibility=id==="ovAll"||(id==="ovKey"&&r.keep.has(k))?"visible":"hidden"
     }
   }
 }
 // Keep comparisons separate from the editable scene, saved HTML and AI context.
 const ref=$("ovReference"),file=$("ovFile"),choose=$("ovChoose"),drop=$("ovRemove");
 const compareBox=$("ovPair"),state=$("ovStatus"),dialog=$("dialog");
 let local="",turn=0;
 const gray=()=>{sample.style.filter=ref.style.filter=$("ovGray").checked?"grayscale(1)":""};
 $("ovGray").onchange=gray;
 function release(){
   ++turn;
   if(local)URL.revokeObjectURL(local);
   local="";ref.replaceChildren();file.value="";
   ref.hidden=drop.hidden=true;compareBox.classList.remove("withReference");
   choose.textContent="同宽对照本地图";state.textContent="PNG / JPEG，仅供本次查看"
 }
 dialog.addEventListener("close",release,{once:true});
 choose.onclick=()=>file.click();drop.onclick=release;
 file.onchange=async()=>{
   const source=file.files[0];if(!source)return;
   const serial=++turn;file.value="";
   const ready=()=>turn===serial&&ref.isConnected&&dialog.open;
   let temp="";
   try{
     if(source.size>32*1024*1024)throw new Error();
     const bytes=new Uint8Array(await source.slice(0,8).arrayBuffer());
     const png=[137,80,78,71,13,10,26,10].every((x,i)=>bytes[i]===x);
     const jpg=bytes[0]===255&&bytes[1]===216&&bytes[2]===255;
     if(!(png||jpg))throw new Error();
     const im=new Image();im.alt="本地对照图";
     temp=URL.createObjectURL(source.slice(0,source.size,png?"image/png":"image/jpeg"));
     im.src=temp;await im.decode();if(!ready())return;
     if(!im.naturalWidth||!im.naturalHeight||im.naturalWidth*im.naturalHeight>40000000)throw new Error();
     if(local)URL.revokeObjectURL(local);
     local=temp;temp="";ref.replaceChildren(im);
     ref.hidden=drop.hidden=false;compareBox.classList.add("withReference");
     choose.textContent="换一张对照图";state.textContent="先看当前稿，再看对照图。关窗即清除，不随工程保存。";gray()
   }catch(_){
     if(ready())state.textContent="请选择可显示的 PNG / JPEG，最多 32 MB 和 4000 万像素。"
   }finally{if(temp)URL.revokeObjectURL(temp)}
 };
 const input=$("ovText");
 input.value=caption;
 if(flow){
   const rings=document.createElementNS(ns,"g");
   rings.style.pointerEvents="none";rings.setAttribute("id","ovRings");sample.append(rings);
   for(const [,a,b,x,y] of routes){
     const c=document.createElementNS(ns,"circle");
     c.setAttribute("cx",x);c.setAttribute("cy",y);c.setAttribute("r",D.width/77);
     c.setAttribute("stroke","#BB351F");c.setAttribute("stroke-width",D.width/377);c.setAttribute("fill","none");
     rings.append(c)
   }
   const review=$("routeList");
   rings.style.display="none";
   review.ontoggle=()=>{rings.style.display=review.open?"":"none"};
   for(const el of review.querySelectorAll("[data-routeitem]")){
     const i=Number(el.dataset.routeitem);
     el.onmouseenter=()=>{for(const [k,c] of Array.from(rings.children).entries())c.style.opacity=k===i?1:.13};
     el.onmouseleave=()=>{for(const c of rings.children)c.style.opacity=1};
     el.onclick=()=>{
       const [,a,b]=routes[i];
       if(input.value!==caption){
         const text=input.value.trim();transaction(()=>{D.overview={...m,caption:text}});
         toast("已保留刚才的图注修改。")
       }
       $("dialog").close();reveal(a);if(b)select([a,b])
     }
   }
 }
 input.oninput=()=>{
   $("ovCount").textContent=overviewCount(input.value);
   $("ovDownload").disabled=!input.value.trim();
   $("ovCommit").disabled=input.value===caption
 };
 input.oninput();
 $("ovDownload").onclick=()=>download(input.value.trim()+"\n","text/plain;charset=utf-8","-caption.txt");
 $("ovCommit").onclick=()=>{
    const text=input.value.trim();
    if(text!==caption)transaction(()=>{D.overview={...m,caption:text}});
    $("dialog").close();toast("图注已应用，请保存编辑版保留修改。")
 }
}
