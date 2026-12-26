// Advice and guarded, single-property fixes. Only declared peers can share paint.
const inspectNames={x:"横坐标",y:"纵坐标",font:"字体",size:"字号",color:"字色",fill:"填色",stroke:"描边",shadow:"阴影",lw:"线宽",bold:"粗体"};
// Keep owner IDs, cell IDs, flow direction and user-defined waypoints intact.
function facePorts(n){
 const before=inspect_connections(D,activeScene),reversed=before.filter(r=>r[0]===n.id&&r[1]==="inward");
 const flip={n:"s",s:"n",e:"w",w:"e"};
 for(const row of reversed){
    const [end,side]=row[3].split(".");
    n[end]=n[end].split(".")[0]+"."+flip[side]
 }
 const next=render_model(D,fonts);
 const after=inspect_connections(D,next);
 if(after.some(r=>r[0]===n.id&&(r[1]==="inward"||r[1]==="through"&&!before.some(v=>v[0]===n.id&&v[1]==="through"&&v[2]===r[2]))))
   throw Error("换边仍会穿入模块，已保留原稿。请移动模块或调整折点。")
}
function adviceList(deep=false){
 const report=inspector_read(D,activeScene),items=[];
 if(deep)report.push(...inspect_connections(D,activeScene));
 for(const [id,kind,ref,field,dx] of report){
   const n=active(id),other=active(ref),name=inspectNames[field]||field;
   let fix=null,detail="";
   if(kind==="style"){
     const fmt=v=>typeof v==="boolean"?(v?"开":"关"):String(v||"无");
     detail="与 "+titleOf(other)+" 的"+name+"不同 · "+fmt(inspector_value(D,n,field))+" → "+fmt(inspector_value(D,other,field));
     if(other&&other.kind===n.kind&&!n.locked&&!["image","vector"].includes(n.kind))
       fix=()=>{if(other[field]===undefined)delete n[field];else n[field]=copy(other[field])}
   }else if(kind==="align"||kind==="near"){
     detail=(kind==="near"?"可能未居中":"与 "+titleOf(other)+" 的"+name+"不齐")+" · "+roundPt(Math.abs(dx))+" pt";
     if(!n.locked&&n.kind!=="link"&&!n.samplePoint&&!members([id],false).some(v=>active(v)?.locked))
       fix=()=>shiftGroup(n,field==="x"?dx:0,field==="y"?dx:0)
   }else if(kind==="inward"){
     detail=(field.startsWith("a.")?"起点":"终点")+"的线段折入「"+titleOf(other)+"」，请核对连接边";
     if(n&&!n.locked&&!n.via?.length&&!n.a_offset&&!n.b_offset&&["n","e","s","w"].includes(n.a.split(".")[1])&&["n","e","s","w"].includes(n.b.split(".")[1])){
       fix=()=>facePorts(n);detail+="。可同时翻转该线接反的端口，保留方向和单格绑定"
     }
   }else if(kind==="through")detail="线段穿过「"+titleOf(other)+"」内部，核对遮挡或改道";
   else if(kind==="operator"||kind==="converge")detail=(kind==="operator"?"不同运算":"两条异色虚线")+"与「"+titleOf(other)+"」共用入口 "+field+"，核对是否需要分开算子或标记互斥";
   else if(kind==="basis")detail="相对变化缺少比较基准。核对参照组、时间点或分母";
   else if(kind==="operand")detail="算式使用 "+field+"，但只看到一路输入。核对来源「"+titleOf(other)+"」是否需要显式连线";
   else if(kind==="corridor")detail="较长说明横在并行支路之间，缩图看是否应改为短标签或移入图注";
   else if(kind==="contrast")detail="与父底色的明暗对比约 "+roundPt(dx)+" 倍，建议检查小字";
   else if(kind==="large")detail="图元过多，跳过跨区域穿线分析。请分区查看。";
   else if(kind==="gap")detail="端点留空 "+roundPt(dx)+" pt，核对连线归属";
   else if(kind==="absent")detail="关联对象隐藏或已移除 · "+ref;
   else if(kind==="face"){
     detail="仅此标签另设字体，可能是特意标注";if(!n.locked)fix=()=>delete n.font
   }else if(kind==="margin")detail=(field==="x"?"左右":"上下")+"留白相差 "+roundPt(dx)+" pt";
   items.push({id,kind,ref,field,detail,fix})
 }
 for(const n of D.nodes){
  if(n.kind==="label"&&!n.hidden){
    const s=labelValue(n).replaceAll("*","").trim();
    const m=s.match(/^([A-Z]{3,9})\s*(?:[·:|—–-]|\n)\s*([A-Za-z][-A-Za-z \n]+)$/)||s.match(/^([A-Z]{3,9})\s*\(([a-zA-Z -]+)\)$/);
    if(m){
      const ws=m[2].split(/[\s-]+/).filter(w=>w&&!/^(and|for|of|the|to|in|with|a)$/i.test(w));
      const initials=ws.map(v=>v[0]).join("").toUpperCase();
      if(Math.abs(initials.length-m[1].length)<=1&&initials!==m[1])items.push({id:n.id,kind:"name",detail:"请核对 "+m[1]+" 的全称 · 按词首读为 "+initials+"，保留领域惯例"})
    }
  }
  if(n.kind!=="image"||n.hidden||!images[n.file])continue;
  const ppi=72*images[n.file].w/n.w;
  if(ppi<170)items.push({id:n.id,kind:"resolution",detail:"约 "+Math.round(ppi)+" ppi · 放大检查图像，优先用清晰原件"})
 }
 return items
}
function ruleChoices(){
 if(sel.length<2)return [];
 const nodes=sel.map(active);
 if(!nodes.every(Boolean))return [];
 const keys=nodes.some(n=>n.kind==="link")?[]:["x","y"];
 if(nodes.every(n=>n.kind===nodes[0].kind)){
   if(nodes[0].kind==="label")keys.push("font","size","color","bold");
   if(["grid","dot","rect","encoder"].includes(nodes[0].kind))keys.push("fill","stroke","shadow","lw");
   if(["link","path"].includes(nodes[0].kind))keys.push("stroke","lw")
 }
 return keys
}
function inspectorPanel(){
 const advice=adviceList(true),rules=D.inspection||[],fields=ruleChoices();
 const scientific=paperFindings().filter(f=>f.warning);
 let top=scientific.length?block("科学关系 · "+scientific.length,scientific.map(f=>elbutton("manuscript:detail:"+f.i,"BookOpen",short(f.r.name,24),f.warning,"linkrow")+note(f.warning)).join("")):"";
 let html=advice.map((v,i)=>'<div class="repair">'+(v.id?'<button class="linkrow" data-act="inspect:goto:'+i+'">'+icon("Target")+'<span>'+h(short(titleOf(active(v.id)),32))+'</span></button>':'')+
   note(v.detail)+(v.fix?elbutton("inspect:fix:"+i,"Check","修复这一项","","outline"):"")+'</div>').join("");
 top+=block("精细检查 · "+advice.length,(html||note("暂无额外建议。样本、计算关系和留白仍需目检。")));
 const setup=fields.length?'<div class="row"><select id="ruleField" aria-label="同级检查属性">'+fields.map(k=>'<option value="'+k+'">'+inspectNames[k]+'</option>').join("")+'</select>'+elbutton("inspect:add","Plus","添加")+'</div>':"";
 return top+block("同级约束",note(fields.length?"以首选的「"+titleOf(chosen())+"」为准，检查选中对象。":"按 Shift 选择两个以上同级对象，再回到此处指定对齐或样式。")+setup+rules.map((rule,i)=>'<div class="repair">'+note((rule.layout===0?"通栏 · ":rule.layout===1?"单栏 · ":"")+rule.ids.map(k=>titleOf(active(k))||k).join(" / ")+" · "+rule.fields.map(k=>inspectNames[k]).join("、"))+elbutton("inspect:remove:"+i,"Trash2","移除约束","","linklike")+'</div>').join(""))
}
function guardChange(change){
 const prior=new Set(layout_review(D,activeScene).map(v=>JSON.stringify(v)));
 change();
 const next=render_model(D,fonts);
 const bad=layout_review(D,next).find(v=>!prior.has(JSON.stringify(v))&&!["tiny","long"].includes(v[1]));
 if(bad)throw Error("会新增版面问题（"+bad[0]+"），未应用。请手动调整。");
 return next
}
function inspectorAction(a){
 const [,op,i]=a.split(":");
 if(op==="add"){
   const field=$("ruleField")?.value;
   if(!ruleChoices().includes(field))return;
   const entry={ids:[...sel],fields:[field]};
   if(D.publication&&["x","y"].includes(field))entry.layout=D.publication.at;
   transaction(()=>{D.inspection??=[];if(!D.inspection.some(r=>JSON.stringify(r)===JSON.stringify(entry)))D.inspection.push(entry)});return
 }
 if(op==="remove"){transaction(()=>D.inspection.splice(Number(i),1));return}
 const v=adviceList(true)[Number(i)];if(!v)return;
 if(op==="goto"){reveal(v.id);if(["through","operator","converge","operand","inward"].includes(v.kind)&&active(v.ref))select([v.id,v.ref]);tab="check";showProps();return}
 if(op!=="fix"||!v.fix)return;
 if(commitPlan(()=>{
   const after=guardChange(v.fix);
   if(inspector_read(D,after).some(([id,k,r,f])=>id===v.id&&k===v.kind&&r===v.ref&&f===v.field))throw Error("该位置由其他对象控制，请检查绑定。")
 },"仅修复所列属性，可撤销")){tab="check";showProps()}
}
