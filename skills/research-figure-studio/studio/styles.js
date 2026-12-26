// Deliberately small whitelist. Never put images, captions, geometry or selections into a style.
const styleStorage="rfs.approved-styles.v1";
const styleKeys=["colors","sizes"];
function cleanStyle(x){
 if(x?.type!=="rfs-style-1"||typeof x.family!=="string"||!x.family||typeof x.name!=="string"||!x.name.trim()||x.name.length>50)throw Error("请选择本编辑器导出的风格文件。");
 const data={type:x.type,name:x.name.trim(),family:x.family.slice(0,100),colors:{},sizes:{},preference:String(x.preference||"").slice(0,240)};
 for(const group of styleKeys){
   if(!x[group]||Array.isArray(x[group])||Object.keys(x[group]).length>160)throw Error("样式项过多或未提供。");
   for(const [k,v] of Object.entries(x[group])){
     if(!/^[a-zA-Z0-9_\u3400-\u9fff .-]{1,60}$/.test(k)||k in Object.prototype)continue;
     if(group==="colors"?(typeof v!=="string"||!/^#[\da-f]{6}$/i.test(v)):!(Number.isFinite(v)&&v>=2&&v<=120))throw Error("样式值不正确 · "+k);
     data[group][k]=v
   }
 }
 return data
}
function styleBook(){
 try{return JSON.parse(localStorage.getItem(styleStorage)||"[]").map(cleanStyle)}catch{return []}
}
function designStyle(name,pref){
 return cleanStyle({type:"rfs-style-1",name,preference:pref,family:resources.families[Number(D.font.slice(1))],colors:D.colors,sizes:D.sizes})
}
function styleProposal(s){
 const keys=new Set();
 function guard(el){if(typeof el==="string")keys.add(el);else if(el&&typeof el==="object")Object.values(el).forEach(guard)}
 D.nodes.filter(n=>n.locked||n.protectStyle).forEach(guard);
 const changes=[];
 const ix=resources.families.indexOf(s.family);
 if(ix>=0&&"f"+ix!==D.font&&!D.nodes.some(n=>n.kind==="label"&&(n.protectStyle||n.locked)&&!n.font))changes.push(["font","font",D.font,"f"+ix]);
 for(const type of styleKeys)for(const [key,value] of Object.entries(s[type])){
    if(!Object.hasOwn(D[type],key)||D[type][key]===value||keys.has(key)||(D.protectedRoles||[]).includes(key))continue;
    if(type==="sizes"&&key==="body"&&D.nodes.some(n=>n.kind==="label"&&(n.protectStyle||n.locked)&&!n.size))continue;
    changes.push([type,key,D[type][key],value])
 }
 return changes
}
function openStyles(){
 panelWide("我的风格",'<div class="styleSplit"><section><h3>记住当前样式</h3>'+note("只保存默认字体、角色颜色、共享字号和你填写的偏好。命名时避免项目名和私密信息。")+
 '<input id="styleName" placeholder="例如 实验室通栏" maxlength="50" aria-label="风格名称"><textarea id="stylePreference" maxlength="240" rows="3" aria-label="构图偏好" placeholder="给下次绘图的提示，例如用两条短虚线分区，保留热图原始色标"></textarea>'+
 '<div class="row"><button id="styleSave" class="primary">保存到本机</button><button id="styleExport" class="outline">导出 JSON</button></div>'+
 '<button id="styleReset" class="linklike" hidden>返回当前图稿样式</button>'+note("浏览器只在同一存储空间保留记录。跨文件、换浏览器或交给 Agent 时用 JSON。构图提示供阅读，不自动重排。")+'</section>'+
 '<section><h3>选择风格</h3><div id="styleBook"></div><button class="outline" id="styleImport">导入 JSON</button><div id="styleDiff"></div></section></div><div id="styleStatus" role="status"></div>');
 const name=$("styleName"),pref=$("stylePreference"),list=$("styleBook"),status=$("styleStatus");
 let saved=styleBook(),viewed=null;
 function info(s){status.textContent=s}
 function render(){
   list.innerHTML=saved.map((s,i)=>'<div class="row"><button class="linkrow" data-use="'+i+'">'+h(s.name)+'</button><button data-drop="'+i+'" aria-label="移除本机风格 '+h(s.name)+'">'+icon("Trash2")+'</button></div>').join("")||note("暂时没有本机记录。")
 }
 function write(data){
   try{localStorage.setItem(styleStorage,JSON.stringify(data));saved=data;render();return true}
   catch{info("当前浏览器无法保存，请导出 JSON。");return false}
 }
 function show(s){
   viewed=s;name.value=s.name;pref.value=s.preference;
   $("styleSave").textContent="保存所选风格";$("styleExport").textContent="导出所选";
   $("styleReset").hidden=false;
   const changes=styleProposal(s);
   const diff=$("styleDiff");
   const value=(k,v)=>k==="font"?resources.families[Number(v.slice(1))]:v;
   diff.innerHTML='<h3>'+h(s.family)+'</h3><div class="styleTones">'+Object.values(s.colors).slice(0,16).map(c=>'<span style="background:'+h(c)+'"></span>').join("")+'</div>'+
    (!resources.families.includes(s.family)?note("当前工程没有该字体，将保留现有字体。"):"")+
    changes.map(([g,k,a,b],i)=>'<label><input type="checkbox" checked data-delta="'+i+'">'+h((g==="font"?"默认字体":k)+" · "+value(g,a)+" → "+value(g,b))+'</label>').join("")+
    (changes.length?'<button class="primary" id="styleApply">应用选中项</button>':note("没有可应用的差异。仅映射同名角色，保留独立设置与受保护的角色。"));
   if($("styleApply"))$("styleApply").onclick=()=>{
     const chosen=all("input:checked",diff).map(el=>changes[+el.dataset.delta]);if(!chosen.length)return;
     const success=commitPlan(()=>guardChange(()=>{for(const [g,k,_,v] of chosen){if(g==="font")D.font=v;else D[g][k]=v}}),"已套用风格，可撤销");
     if(success){$("dialog").close();tab="theme";showProps()}else info("本次更改产生新的版面问题，已保留原图。请减少改动。")
   };
   info("正在查看 "+s.name+"。应用前请核对色标、锁定对象和语义。")
 }
 list.onclick=e=>{
   const b=e.target.closest("button");if(!b)return;
   if(b.dataset.use!==undefined)show(saved[+b.dataset.use]);
   if(b.dataset.drop!==undefined){
     const i=+b.dataset.drop;
     if(b.dataset.confirm!=="true"){b.dataset.confirm="true";b.textContent="确认删除";return}
     if(write(saved.filter((s,j)=>i!==j))){$("styleDiff").innerHTML="";info("已从本机移除。")}
   }
 };
 function capture(save){
  try{
    const s=viewed?cleanStyle({...viewed,name:name.value,preference:pref.value}):designStyle(name.value||"我的风格",pref.value);
    if(!save){download(JSON.stringify(s,null,2),"application/json",".style.json");return}
    if(saved.some(t=>t.name===s.name)){info("名称已经存在。请用新名称保存或移除旧记录。");return}
    if(write([s,...saved])){name.value=s.name;info("已在本机保存 "+s.name)}
  }catch(err){info(err.message)}
 }
 $("styleReset").onclick=()=>openStyles();
 $("styleSave").onclick=()=>capture(true);$("styleExport").onclick=()=>capture(false);
 $("styleImport").onclick=()=>{$("loadStyle").value="";$("loadStyle").click()};
 $("loadStyle").onchange=async e=>{
   const file=e.target.files[0];if(!file)return;
   try{if(file.size>65536)throw Error("风格文件应小于 64 KB");show(cleanStyle(JSON.parse(await file.text())))}catch(err){info(err.message)}
 };
 render()
}
