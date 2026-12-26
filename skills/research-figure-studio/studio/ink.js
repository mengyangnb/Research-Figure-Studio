// Estimate the mass of printed graphics locally. Never score the quality of a contribution.
function inkBreaks(counts,points,across){
 const trim=Math.max(1,Math.floor(counts.length*.075)),pieces=[];
 let start=null;
 for(let i=trim;i<=counts.length-trim;i++){
    const low=i<counts.length-trim&&counts[i]/across<.009;
    if(low&&start===null)start=i;
    else if(!low&&start!==null){
       const s=points/counts.length;
       if((i-start)*s>=8&&start>trim&&i<counts.length-trim)pieces.push({start:start*s,end:i*s,pt:(i-start)*s});
       start=null
    }
 }
 return pieces.sort((a,b)=>b.pt-a.pt)
}
function inkRead(a,b,w,H,ptW,ptH){
 const xs=new Uint32Array(w),ys=new Uint32Array(H);
 let dark=0,white=0,chroma=0,letters=0,visible=0;
 for(let i=0;i<a.length;i+=4){
    const r=a[i],g=a[i+1],bl=a[i+2],l=.2126*r+.7152*g+.0722*bl,spread=Math.max(r,g,bl)-Math.min(r,g,bl);
    if(l<155)dark++;
    if(l>245&&spread<17)white++;
    if(spread>32)chroma++;
    if(l<200){
       visible++;xs[(i>>2)%w]++;ys[Math.floor((i>>2)/w)]++;
       if(Math.max(Math.abs(b[i]-r),Math.abs(b[i+1]-g),Math.abs(b[i+2]-bl))>30)letters++
    }
 }
 const total=w*H;
 return {x:inkBreaks(xs,ptW,H),y:inkBreaks(ys,ptH,w),ink:dark/total,white:white/total,color:chroma/total,share:letters/Math.max(1,visible)}
}
async function inkProof(item,model,cache){
 const w=item.width,H=item.height,z=Math.min(800/w,540/H);
 const canvas=document.createElement("canvas");
 canvas.width=Math.max(1,Math.round(w*z*2));canvas.height=Math.max(1,Math.round(H*z*2));
 const pen=canvas.getContext("2d");
 const thumb=document.createElement("canvas");
 thumb.width=Math.max(1,Math.round(w*z));thumb.height=Math.max(1,Math.round(H*z));
 const flat=thumb.getContext("2d",{willReadFrequently:true});
 await document.fonts.ready;
 const layers=item.nodes.filter(n=>!n.hidden).flatMap(n=>model.groups[n.id].parts);
 if(layers.length>120000)throw Error("图元过多，请使用离线版面检查");
 for(const p of layers)if(p.kind==="image"&&!cache.has(p.file)){
   const src=images[p.file]?.uri;
   if(!/^data:image\/(?:png|jpe?g);base64,/i.test(src||""))throw Error("仅测量已嵌入的 PNG 或 JPEG");
   const image=new Image();image.src=src;await image.decode();cache.set(p.file,image)
 }
 const line=points=>{
   pen.beginPath();
   for(const [j,t] of points.entries())j?pen.lineTo(...t):pen.moveTo(...t)
 };
 const sample=hideLabels=>{
    pen.setTransform(canvas.width/w,0,0,canvas.height/H,0,0);
    pen.fillStyle="white";pen.fillRect(0,0,w,H);pen.lineJoin="round";
    for(const p of layers){
       if(p.kind==="text"){
          if(!hideLabels){
             pen.font=(p.italic?"italic ":"")+(p.bold?"700 ":"400 ")+p.size+"px Studio"+p.face+', "' +fonts[p.face].family+'"';
             pen.fontKerning="none";pen.fillStyle=p.color;pen.fillText(p.text,p.x,p.base)
          }
       }else if(p.kind==="image"){
          pen.drawImage(cache.get(p.file),p.x,p.y,p.w,p.h)
       }else{
          pen.beginPath();
          if(p.kind==="rect")pen.rect(p.x,p.y,p.w,p.h);
          else if(p.kind==="dot")pen.ellipse(p.x+p.w/2,p.y+p.h/2,p.w/2,p.h/2,0,0,Math.PI*2);
          else line(p.pts);
          if(p.fill){pen.closePath();pen.fillStyle=p.fill;pen.fill()}
          if(p.stroke&&p.lw>0){pen.lineWidth=p.lw;pen.setLineDash(p.dash?[3,2]:[]);pen.strokeStyle=p.stroke;pen.stroke()}
          if(p.tip?.length){line(p.tip);pen.fillStyle=p.stroke;pen.fill()}
       }
    }
    flat.drawImage(canvas,0,0,thumb.width,thumb.height);
    return flat.getImageData(0,0,thumb.width,thumb.height).data
 };
 return inkRead(sample(false),sample(true),thumb.width,thumb.height,w,H)
}
function inkPanel(options,subset,root){
 const toggle=document.createElement("button");toggle.className="outline";toggle.id="pressCheck";
 toggle.type="button";toggle.textContent="看留白";toggle.setAttribute("aria-pressed","false");
 options.appendChild(toggle);
 const section=document.createElement("div");section.className="inkLedger";section.hidden=true;
 section.setAttribute("aria-live","polite");root.appendChild(section);
 const cache=new Map();
 let enabled=false,run=0;
 const reset=()=>{
    for(const entry of subset)for(const mark of all(".inkMark",entry.box))mark.remove();
    section.hidden=true;toggle.textContent="看留白";toggle.setAttribute("aria-pressed","false");
    enabled=false;run++
 };
 toggle.onclick=async()=>{
    if(enabled){reset();return}
    enabled=true;const token=++run;
    toggle.textContent="收起留白";toggle.setAttribute("aria-pressed","true");
    section.hidden=false;section.textContent="正在本地对照原图和去字稿…";
    const pct=v=>(v*100).toFixed(1)+"%";
    try{
       const notes=[];
       for(const [i,entry] of subset.entries()){
          const {box,item,model}=entry;
          const stats=entry.ink||(entry.ink=await inkProof(item,model,cache));
          if(!root.isConnected||run!==token)return;
          const svg=box.querySelector("svg");
          for(const [dir,tint] of [["x","#00667b"],["y","#bc244a"]])for(const itemGap of stats[dir].slice(0,4)){
             const vert=dir==="x",step=itemGap.pt;
             const boxMark=document.createElementNS(ns,"rect");
             const attr={class:"inkMark",x:vert?itemGap.start:0,y:vert?0:itemGap.start,width:vert?step:item.width,height:vert?item.height:step,fill:tint,"fill-opacity":.135,stroke:tint,"stroke-opacity":.55,"stroke-width":.55,"pointer-events":"none"};
             for(const [k,v] of Object.entries(attr))boxMark.setAttribute(k,v);
             svg.appendChild(boxMark)
          }
          const best=stats.y[0]?.pt||0,side=stats.x[0]?.pt||0;
          notes.push('<div><b>'+(subset.length>1?"稿 "+(i+1):"当前图")+'</b><span>近白 '+pct(stats.white)+'　显色 '+pct(stats.color)+'　暗色 '+pct(stats.ink)+'</span><span>文字相关深色笔画 '+pct(stats.share)+'</span><span>最宽横带 '+(best?best.toFixed(1)+" pt":"无")+'　纵带 '+(side?side.toFixed(1)+" pt":"无")+'</span></div>')
       }
       section.innerHTML='<div class="inkReadings">'+notes.join("")+'</div><p>按完整印刷图估算，文字项为隐藏标签时发生变化的深色像素占比。仅标出连续至少 8 pt、每行或列深色像素少于 0.9% 的稀疏带。玫红为横带，蓝绿为纵带。注意核对浅色图层和穿过的细线，分隔留白可保留。</p>'
    }catch(e){
       if(run===token){reset();section.hidden=false;section.textContent="无法测量这张预览。"+e.message}
    }
 };
 return reset
}
