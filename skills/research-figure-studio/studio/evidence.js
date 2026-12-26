// Rechecking files is explicit and local. Transient comparisons are never added to a saved project.
const fileChecks=new Map();
const checkID=s=>JSON.stringify([s.file,s.lines,s.sha256,s.block]);
const judgement={review:"待人工审阅",aligned:"记录为一致",conflict:"已记录差异",simplified:"图中已简化"};
function sourceWarning(r){
 for(const s of r.sources||[]){
    const x=fileChecks.get(checkID(s));
    if(x?.warn)return x.note;
    if(s.status==="conflict")return "实现与图文有差异，请核对";
 }
 return ""
}
function selectionEvidence(){
 const list=paperFindings().filter(v=>v.r.ids.some(id=>sel.includes(id))||v.r.edge?.some(id=>sel.includes(id))||v.r.inputs?.some(id=>sel.includes(id)));
 if(!list.length)return "";
 return '<div class="selectionEvidence">'+list.map(({i,r,warning})=>'<button class="linkrow" data-act="manuscript:detail:'+i+'">'+icon(warning?"TriangleAlert":"BookOpen")+'<span>'+h(r.name)+'<small>'+h(warning||(r.sources?.length?"正文与 "+r.sources.length+" 处实现":"查看原文依据"))+'</small></span>'+icon("ChevronRight")+'</button>').join("")+'</div>'
}
function codeDetails(r,i){
 if(!r.sources?.length)return "";
 return '<div class="sourcePanel"><b>实现与配置</b>'+r.sources.map((s,j)=>{
  const record=fileChecks.get(checkID(s)),url=String(s.url||"");
  const remote=/^https:\/\/[^\s]+$/.test(url)?'<a target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer" href="'+h(url)+'">打开公开源码 ↗</a>':"";
  return '<section><div><b>'+h(s.file)+' · L'+h(s.lines[0]===s.lines[1]?s.lines[0]:s.lines.join("–"))+'</b><small>'+h(judgement[s.status]||"待核对")+'</small></div>'+
   (s.excerpt?'<pre>'+h(s.excerpt)+'</pre>':'')+note(s.note||"请按记录的代码路径核对该关系。")+
   '<small title="'+h(s.sha256)+'">SHA-256　'+h(s.sha256.slice(0,12))+(s.revision?'　Git '+h(s.revision.slice(0,9)):'')+'</small>'+
   '<div class="row">'+elbutton("evidence:"+i+":"+j,"FolderOpen","对照本地文件","选择当前版本的同名文件，仅本机比较","outline")+remote+'</div>'+
   (record?'<p class="'+(record.warn?"sourceWarn":"featureLead")+'">'+h(record.note)+'</p>':'')+'</section>'
 }).join("")+note("状态由制图人记录。文件比对只验证保存的行是否变化，结果保留到本次编辑结束。")+'</div>'
}
async function contentDigest(bytes){
 if(!globalThis.crypto?.subtle)throw Error("浏览器不支持本地比对，请通过本机启动器打开。");
 return [...new Uint8Array(await crypto.subtle.digest("SHA-256",bytes))].map(n=>n.toString(16).padStart(2,"0")).join("")
}
function evidenceAction(a){
 const [,row,col]=a.split(":"),entry=D.manuscript.checks[+row].sources[+col];
 const picker=$("verifyFile");picker.value="";
 picker.onchange=async()=>{
   const file=picker.files[0];if(!file)return;
   try{
     if(file.name!==entry.file.split("/").pop())throw Error("请选取同名文件 "+entry.file);
     if(file.size>8000000)throw Error("请选择 8 MB 内的源码文件");
     const data=await file.arrayBuffer(),same=await contentDigest(data)===entry.sha256;
     const rows=new TextDecoder("utf-8",{fatal:true}).decode(data).replace(/\r\n?/g,"\n").split("\n");
     const [start,end]=entry.lines;
     const hash=await contentDigest(new TextEncoder().encode(rows.slice(start-1,end).join("\n")));
     if(D.manuscript?.checks[+row]?.sources?.[+col]!==entry)return;
     fileChecks.set(checkID(entry),{warn:hash!==entry.block,note:hash!==entry.block?"所选行已修改或移动，需回看实现":same?"文件与记录相同":"文件其他部分已变，所选行未变"});
     review();showProps();paperDetail(+row)
   }catch(err){const p=document.createElement("p");p.className="sourceWarn";p.textContent=err.message;$("dialogBody").prepend(p)}
 };picker.click()
}
