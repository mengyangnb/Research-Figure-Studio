// Persist a compact property journal, never past prompts or overwritten label text.
const keepKeys=new Set("fill stroke shadow lift lw color size font text bold italic x y dx dy w h dash arrow route via highlight align_to align gap selected step parent hidden a b a_offset b_offset".split(" "));
const keepNames={fill:"填色",stroke:"边线",shadow:"阴影",lift:"阴影偏移",lw:"线宽",color:"字色",text:"文字",bold:"字重",italic:"斜体",size:"字号",font:"字体",x:"水平位置",y:"垂直位置",w:"宽度",h:"高度",dx:"水平偏移",dy:"垂直偏移",highlight:"选中色",route:"路径",a:"起点",b:"终点",gap:"间距",step:"层间距",a_offset:"起点偏移",b_offset:"终点偏移",via:"折点",dash:"虚线",arrow:"箭头",parent:"跟随对象","*":"整体"};
function keepName(path){
 const tokens=path.split("."),k=tokens.at(-1);
 return (tokens[0]==="parts"?tokens[1]+" · ":"")+(keepNames[k]||k)
}
function bookFields(doc,report){
 const ids=new Set(doc.nodes.map(n=>n.id)),book=new Map();
 function add(id,fields){
  if(!ids.has(id)||!Array.isArray(fields))return;
  const keys=book.get(id)||new Set();
  for(let f of fields){
    if(typeof f!=="string")continue;
    if(f==="$added"||f==="locked"&&doc.nodes.some(n=>n.id===id&&n.locked))f="*";
    if(f==="*"||f.endsWith(".*")||keepKeys.has(f.split(".").at(-1))||f.startsWith("align_to."))keys.add(f)
  }
  if(keys.size)book.set(id,keys)
 }
 for(const [id,fields] of Object.entries(report||{}))add(id,fields);
 const globals=new Set(report?.$document||[]);
 if(globals.size)for(const n of doc.nodes){
   const fields=[];
   for(const [sub,v] of [["",n],...Object.entries(n.parts||{})]){
     const path=sub?"parts."+sub+".":"";
     for(const key of ["fill","color","stroke","shadow","highlight"]){
       if(v[key]&&globals.has("colors."+v[key]))fields.push(path+key)
     }
     if(n.kind==="label"){
       const size=v.size??n.size??"body";
       if(globals.has("sizes."+size))fields.push(path+"size");
       if(!v.font&&!n.font&&globals.has("font"))fields.push(path+"font")
     }
   }
   add(n.id,fields)
 }
 for(const [id,fields] of Object.entries(doc.journal?.pins||{}))add(id,fields);
 for(const row of (doc.journal?.rounds||[]))for(const [id,fields] of Object.entries(row.what||{}))add(id,fields);
 return book
}
function keepHints(items,pool){
 const book=bookFields(D,editReport());
 for(const item of items){
   const t=pool.get(item.key);if(!t||t.readonly||!book.has(t.id))continue;
   const kept=new Set();
   for(const f of book.get(t.id)){
     if(t.sub&&f!=="*"&&!f.startsWith("parts."))continue;
     if(f.startsWith("parts.")&&!t.sub){kept.add("parts");continue}
     if(f.startsWith("parts.")&&f.split(".")[1]!==t.sub)continue;
     let k=f.split(".").at(-1);
     if(k==="*")k="object";
     if(keepKeys.has(k)||k==="object")kept.add(k)
   }
   if(kept.size)item.preserve=[...kept].slice(0,22)
 }
}
function journalUpdate(doc,diff,reason){
 const what={};
 for(const [k,v] of Object.entries(diff))if(k!=="$document"&&Array.isArray(v)&&v.length)what[k]=v.slice(0,90);
 if(!Object.keys(what).length)return;
 const j=doc.journal??={};
 j.index=(Number(j.index)||0)+1;
 j.rounds=[{number:j.index,reason,what},...(j.rounds||[])].slice(0,24)
}
function inspectedState(doc,scene,id,field){
 const n=doc.nodes.find(t=>t.id===id),g=scene.groups[id];
 if(!n||!g||n.hidden)return null;
 const a=field.split("."),sub=a[0]==="parts"?a[1]:"",key=a.at(-1);
 const p=sub?g.parts.find(t=>t.part===sub):null;
 if(sub&&!p)return null;
 const raw=field.split(".").reduce((x,k)=>x?.[k],n);
 if(key==="*")return p||[n,g.box,g.parts];
 const b=p?.box||g.box;
 if(["x","dx","y","dy","w","h"].includes(key)){
  const x=key==="x"||key==="dx"?b[0]+b[2]:key==="y"||key==="dy"?b[1]+b[3]:key==="w"?2*(b[2]-b[0]):2*(b[3]-b[1]);
  return [raw,roundPt(x*.5)]
 }
 if(keepKeys.has(key)&&["color","fill","stroke","size","text","font","bold","italic"].includes(key)){
   const objs=p?[p]:g.parts;
   return [raw,[...new Set(objs.map(t=>t[key]??null))]]
 }
 return raw??null
}
function guardChanges(base,proposed,book,diff){
 if(!book.size)return [];
 const a=render_model(base,fonts),b=render_model(proposed,fonts),hits=[];
 for(const [id,fields] of book){
  for(const f of fields){
    const v=inspectedState(base,a,id,f),w=inspectedState(proposed,b,id,f);
    if((diff[id]||[]).includes(f)||JSON.stringify(v)!==JSON.stringify(w)){
      const show=x=>{
        if(x==null)return "未设置";
        if(f.endsWith("*"))return "见下方对照";
        if(Array.isArray(x)&&x.length===2){
          if(Array.isArray(x[1])&&x[1].filter(a=>a!=null).length===1)return short(String(x[1].find(a=>a!=null)),60);
          if(typeof x[1]==="number"&&/^(d?x|d?y|w|h)$/.test(f.split(".").at(-1)))return x[1]+" pt";
          if(x[0]!=null&&f!=="lift"&&f!=="via")return short(String(x[0]),70)
        }
        return typeof x==="string"?x:short(JSON.stringify(x),65)
      };
      hits.push({id,field:f,before:show(v),after:show(w)})
    }
  }
 }
 return hits
}
function decisionBox(before,pending,delta,conflicts,finish,reason="选区修改",readingHints=[]){
 const snapshot=JSON.stringify([sel,part]);
 const total=Object.keys(delta).filter(id=>id!=="$document").length;
 const headline=conflicts.length?"将影响 "+conflicts.length+" 项已确认设置":"核对这次修改";
 const label=id=>{const n=active(id);return n?(titleOf(n)||id)+" · "+(kindName[n.kind]||n.kind):id};
 const fields=Object.entries(delta).filter(([id])=>id!=="$document").slice(0,35)
   .map(([id,fields])=>'<div class="jrLine"><b>'+h(label(id))+'</b><span>'+h(fields.map(keepName).join("、"))+'</span></div>').join("");
 const rows=conflicts.slice(0,35).map(t=>'<div class="jrConflict"><b>'+h(label(t.id))+' · '+h(keepName(t.field))+'</b><span>'+h(t.before)+'</span> → <span>'+h(t.after)+'</span></div>').join("");
 panelWide(headline,'<div class="row jrSummary">'+note(reason+"，涉及 "+total+" 个对象。关闭窗口将保留原稿。")+
  '<button class="outline" id="revisionScope" hidden>查看全图</button></div>'+
  '<div class="revisionPair"><section><b>当前稿</b><div id="beforeRevision"></div></section><section><b>拟采用</b><div id="afterRevision"></div></section></div>'+
  (readingHints.length?'<p class="traceCaution">请复查读图关系　'+h(readingHints.join("。"))+'</p>':"")+rows+(total>35||conflicts.length>35?note("先列出 35 项，建议缩小选区逐步核对。"):"")+
  '<details open><summary>本次涉及的属性</summary>'+fields+'</details><div class="row jrFooter"><button class="outline" data-act="dismiss">保留原稿</button><button class="primary" id="acceptRevision">'+(conflicts.length?"允许本次覆盖":"应用修改")+'</button></div>');
 const base=JSON.parse(before);
 const A=previewDoc(base,$("beforeRevision")),B=previewDoc(pending,$("afterRevision"));
 const subjects=conflicts.length?conflicts:Object.entries(delta).flatMap(([id,list])=>list.map(field=>({id,field})));
 const boxes=[];
 for(const {id,field} of subjects)for(const scene of [A,B]){
    const g=scene.groups[id],sub=field.startsWith("parts.")?field.split(".")[1]:"";
    if(g)boxes.push(g.partbox[sub]||g.box)
 }
 if(boxes.length){
   const x=Math.min(...boxes.map(b=>b[0])),y=Math.min(...boxes.map(b=>b[1])),w=Math.max(...boxes.map(b=>b[2]))-x,H=Math.max(...boxes.map(b=>b[3]))-y;
   const pad=Math.min(23,Math.max(6,Math.max(w,H)*.105));
   const close=[x-pad,y-pad,w+2*pad,H+2*pad],wide=[0,0,Math.max(base.width,pending.width),Math.max(base.height,pending.height)];
   const btn=$("revisionScope");let whole=close[2]>=wide[2]&&close[3]>=wide[3];
   btn.hidden=whole;
   const display=()=>{
     for(const svg of all(".revisionPair svg"))svg.setAttribute("viewBox",(whole?wide:close).join(" "));
     btn.textContent=whole?"查看局部":"查看全图";
     document.querySelector(".revisionPair").classList.toggle("expanded",whole)
   };
   btn.onclick=()=>{whole=!whole;display()};display()
 }
 $("acceptRevision").onclick=()=>{
  $("dialog").close();
  if(JSON.stringify(D)!==before||JSON.stringify([sel,part])!==snapshot||comparing||running){toast("原稿或选区已有变化，请重试。");return}
  D=pending;finish()
 }
}
function openJournal(){
 const j=D.journal||{},book=bookFields(D,editReport()),what=part?"parts."+part+".*":"*";
 const pinned=!!sel.length&&sel.every(id=>(j.pins?.[id]||[]).includes(what));
 const listing=map=>Object.entries(map).map(([id,keys])=>'<div class="jrLine"><b>'+h(titleOf(active(id))||id)+'</b><span>'+h(keys.map(keepName).join("、"))+'</span></div>').join("");
 const val=Object.fromEntries([...book].map(([k,s])=>[k,[...s]]));
 const history=(j.rounds||[]).map(r=>'<details><summary>第 '+h(r.number)+' 轮　'+h(r.reason)+' · '+Object.keys(r.what).length+' 个对象</summary>'+listing(r.what)+'</details>').join("");
 showDialog("多轮修改保护",note("手调和已应用的属性自动受保护。新指令或换构图影响它们时，先由你决定是否覆盖。手动编辑与撤销仍然自由。")+
 '<label class="row flush"><input type="checkbox" id="alwaysCheck" '+(j.preview?'checked':'')+'> 每次自然语言修改先核对</label>'+
 '<button id="pinChoice" class="outline full" '+(sel.length?"":"disabled")+'>'+(pinned?"取消额外保护":"额外保护")+' · '+h(selectionTitle())+'</button>'+
 '<h3>受保护的对象　'+book.size+'</h3>'+(listing(val)||note("暂未修改，可先选中要保留的对象或单格。"))+
 '<h3>近期修改</h3>'+(history||note("采纳修改后会显示对象和属性。"))+
 note("保存的编辑版与独立代码只记录最近 24 轮操作类别和字段，不保留旧指令与被替换的文案。提交时仅提示当前选区的相关字段。"));
 $("alwaysCheck").onchange=e=>transaction(()=>{(D.journal??={}).preview=e.target.checked});
 $("pinChoice").onclick=()=>{
  transaction(()=>{
    const pins=(D.journal??={}).pins??={};
    for(const id of sel){
      const s=new Set(pins[id]||[]);if(pinned)s.delete(what);else s.add(what);
      if(s.size)pins[id]=[...s];else delete pins[id]
    }
  });
  openJournal()
 }
}
