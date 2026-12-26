// Put the actual printed stages side by side. Only items explicitly paired by
// the author may share paint. A reading path is never a data dependency.
function markStatus(doc,scene,id){
 const [root,sub,extra]=id.split("--"),n=doc.nodes.find(o=>o.id===root);
 if(!n||n.hidden||extra!==undefined)return null;
 const simple=!id.includes("--")&&!n.frameGroup&&["dot","rect","encoder"].includes(n.kind);
 const cell=n.kind==="grid"&&/^r[1-9]\d*c[1-9]\d*$/.test(sub||"");
 const mark=n.kind==="vector"&&n.marks.some(m=>m.id===sub);
 if(!simple&&!cell&&!mark)return null;
 const color=witness_fill(scene,id);
 if(!/^#[0-9a-f]{6}$/i.test(color))return null;
 let locked=false,ancestor=n;
 const seen=new Set();
 while(ancestor&&!seen.has(ancestor.id)){
   seen.add(ancestor.id);
   if(ancestor.locked||ancestor.hidden)locked=true;
   ancestor=ancestor.parent?doc.nodes.find(o=>o.id===ancestor.parent):null
 }
 return {root,sub,n,color,locked}
}
function paintWitness(cue,key){
 if(!Array.isArray(cue.sameMark)||cue.sameMark.length>12||!cue.sameMark.includes(key)||
    !cue.sameMark.every(id=>cue.path.includes(id)))throw Error("阅读顺序不代表同一标记。");
 const source=markStatus(D,activeScene,key);
 if(!source)throw Error("源标记缺失或无填色。");
 const next=copy(D),scope=new Set();
 for(const id of cue.sameMark){
    const item=markStatus(next,activeScene,id);
    if(!item)throw Error("有标记已移除或无法核对，未改动图稿。");
    if(item.color===source.color)continue;
    if(item.locked)throw Error("相关标记或其父组已锁定，未改动图稿。");
    if(item.sub){
       const rows=item.n.parts??={};(rows[item.sub]??={}).fill=source.color
    }else{
       if(item.n.parts?.body?.fill!=null)item.n.parts.body.fill=source.color;
       else item.n.fill=source.color
    }
    scope.add(item.root)
 }
 if(!scope.size)throw Error("这些标记的填色已经相同。");
 const scene=render_model(next,fonts);
 if(cue.sameMark.some(id=>markStatus(next,scene,id)?.color!==source.color))throw Error("目标填色无法复现，请分别核对。");
 adoptFrame(next,scope,"统一标记填色")
}
function installWitness(root,subset,go){
 const panel=document.createElement("section");panel.className="witnessStrip";panel.hidden=true;
 root.append(panel);
 const current=subset.find(p=>p.item===D)||subset[0],live=current?.item===D;
 let open=false,shown=null,step=0;
 function refresh(){
   const cue=shown;
   panel.hidden=!cue?.path||cue.path.length<2;
   panel.replaceChildren();
   if(panel.hidden)return;
   const {model,item}=current,keys=cue.path,active=keys[step];
   const linked=Array.isArray(cue.sameMark)?cue.sameMark:[];
   const repeats=linked.map(key=>markStatus(item,model,key));
   const lost=repeats.some(v=>!v),colors=new Set(repeats.map(v=>v?.color));
   const different=!lost&&colors.size>1;
   const message=lost?"标记缺失，需重查":different?"标记填色有差异":linked.length?"同一标记填色一致":"";
   panel.innerHTML='<div class="witnessBar"><button class="outline" id="pathStrip" aria-expanded="'+open+'">'+(open?"收起局部":"并排看局部")+'</button>'+
     '<span class="'+(different||lost?"traceCaution":"")+'">'+h(message)+'</span>'+
     (open?'<small>'+(live?"当前稿":"预览稿")+' · 各步按内容放大，点局部对读。'+(linked.length?"下划线标出同一记号。":"")+'</small>':"")+'</div>';
   $("pathStrip").onclick=()=>{open=!open;refresh()};
   if(!open)return;
   const row=document.createElement("div");row.className="witnessRow";panel.append(row);
   const muted=$("storyMute").checked;
   if($("storyGray").checked)row.style.filter="grayscale(1)";
   const buf=document.createDocumentFragment();
   let chosen;
   for(const [i,key] of keys.entries()){
      const cell=document.createElement("button"),[owner,part]=key.split("--");
      cell.type="button";cell.className="witnessThumb";
      cell.setAttribute("aria-current",String(i===step));
      cell.dataset.pathIndex=String(i);cell.title=key;
      if(linked.includes(key))cell.dataset.paired="yes";
      const dim=reading_box(model,key),g=model.groups[owner];
      const n=item.nodes.find(v=>v.id===owner);
      if(!n||n.hidden||!dim.length||!g){cell.disabled=true;cell.textContent="缺失"}
      else{
        const [l,t,r,b]=dim,dx=r-l,dy=b-t,pad=Math.max(1,.12*Math.max(dx,dy));
        const svg=document.createElementNS(ns,"svg");
        svg.setAttribute("viewBox",[l-pad,t-pad,dx+2*pad,dy+2*pad].join(" "));
        svg.setAttribute("aria-hidden","true");svg.style.fontKerning="none";svg.style.fontVariantLigatures="none";
        const within=p=>p.part===part;
        const visible=item.nodes.filter(v=>{
           if(v.hidden)return false;
           if(owner===v.id)return true;
           if(part||v.parent!==owner||v.kind!=="label")return false;
           const q=model.groups[v.id].box;
           return q[0]>=l-pad&&q[1]>=t-pad&&q[2]<=r+pad&&q[3]<=b+pad
        }).map(v=>model.groups[v.id]);
        svg.innerHTML=visible.map(group=>group_svg(part?{...group,parts:group.parts.filter(within)}:group,fonts,images,true)).join("");
        for(const elem of all("[id]",svg))elem.removeAttribute("id");
        if(muted)for(const elem of all("text",svg))elem.style.visibility="hidden";
        cell.append(svg);
        cell.onclick=()=>go(i)
      }
      const desc=document.createElement("span");
      desc.textContent=(i+1)+"　"+(part||n?.alias||key);cell.append(desc);buf.append(cell);
      if(i===step)chosen=cell
   }
   row.append(buf);
   if(chosen)row.scrollLeft=chosen.offsetLeft-(row.clientWidth-chosen.offsetWidth)/2;
   if(!live||!different)return;
   const bar=panel.querySelector(".witnessBar");
   if(!linked.includes(active)){
      const hint=document.createElement("small");hint.textContent="选中有下划线的局部作为颜色来源。";bar.append(hint);return
   }
   const button=document.createElement("button");button.className="outline";button.id="useMarkColor";
   button.textContent="按第 "+(step+1)+" 处统一填色";bar.append(button);
   button.onclick=()=>{try{paintWitness(cue,active)}catch(e){toast(e.message,4600)}}
 }
 const update=(cue,i)=>{shown=cue;step=i;refresh()};
 update.refresh=refresh;
 return update
}
