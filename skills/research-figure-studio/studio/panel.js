const palette=["#172D3E","#486F95","#78A3C8","#D7E6F5","#D8ECE9","#5FA699","#1C766B","#B09BCA","#E5DBF0","#DB884C","#F6DCA9","#E6B4AE","#F3F5F8","#FFFFFF","#000000"];
function elbutton(action,glyph,label,title="",cls=""){
 return `<button type="button" data-act="${h(action)}" title="${h(title||label)}" aria-label="${h(title||label)}" class="${cls}">${glyph?icon(glyph):""}${h(label)}</button>`
}
const block=(title,inside,extra="")=>`<section class="block">${title?`<div class="row"><h3>${h(title)}</h3><span class="push"></span>${extra}</div>`:""}${inside}</section>`;
const note=txt=>`<p class="note">${h(txt)}</p>`;
const subhead=t=>`<div class="muted">${h(t)}</div>`;
const field=(key,caption,value,step=.5,min=-5000,max=5000,disabled=false)=>
 `<label class="prop${disabled?" disabled":""}"><span>${h(caption)}</span><input type="number" value="${roundPt(value)}" data-field="${h(key)}" aria-label="${h(caption)}" step="${step}" min="${min}" max="${max}" ${disabled?"disabled":""}></label>`;
const checkField=(key,name,on)=>`<label class="check"><input type="checkbox" data-field="${h(key)}" ${on?"checked":""}>${h(name)}</label>`;
function inputSelect(key,v,options,name){
 return `<select data-field="${h(key)}" aria-label="${h(name)}">${options.map(([k,t])=>`<option value="${h(k)}" ${String(k)===String(v)?"selected":""}>${h(t)}</option>`).join("")}</select>`
}
function colorField(key,value,caption,paletteRow=false){
 const hex=ink(D,value)||"#ffffff";
 return `<div class="colorline"><div class="colorbox"><input type="color" value="${h(hex)}" data-field="${h(key)}" aria-label="${h(caption)}"><input class="hex" type="text" aria-label="${h(caption)}色号" data-field="${h(key)}" value="${h(hex.toUpperCase())}" maxlength="7" spellcheck="false"><span class="muted">${h(caption)}</span></div></div>`+
 (paletteRow?`<div class="swatches">${palette.map(c=>`<button data-quick="${h(key)}" data-value="${c}" style="background:${c}" title="${c}" aria-label="${c}" class="swatch ${c===hex.toUpperCase()?"selected":""}"></button>`).join("")}</div>`+templateTones(key,hex):"")
}
function btns(items){
 return '<div class="btns">'+items.map(([op,ic,title,on])=>elbutton(op,ic,"",title,on?"on":"")).join("")+'</div>'
}
function segment(options,selected){
 return '<div class="seg">'+options.map(([a,b])=>elbutton(a,"",b,"",a===selected?"on":"")).join("")+'</div>'
}
function fontList(){return resources.families.map((n,i)=>["f"+i,n])}
function issueList(){
 if(!issues.length)return block("",`<div class="row">${icon("CircleCheck")}<h2>未发现明显的排版问题</h2></div>`+
 note("已检查画布边界、文字与图片重叠、穿字连线、字号和缺字。仍需人工确认公式、数据与连接方向。"));
 return block(issues.length+" 处待核对",issues.map(v=>`<button class="linkrow" data-pick="${h(v.id)}">${icon("TriangleAlert")}<span style="white-space:normal;overflow-wrap:anywhere">${h(titleOf(active(v.id)))}<br><small>${h(v.label)}</small></span></button>`).join(""))
}
function themeSettings(){
 const visible=D.nodes.filter(n=>n.kind==="label");
 const roles=Object.keys(D.colors).filter(key=>D.nodes.some(d=>JSON.stringify(d).includes('"'+key+'"')));
 const n=visible.length;
 return block("字体与印刷宽度",inputSelect("themeFont",D.font,fontList(),"全图字体")+
   '<div class="grid">'+field("paperWidth","宽 mm",D.width*25.4/72,.1,30,480)+field("paperHeight","高 mm",D.height*25.4/72,.1,1,480,true)+'</div>'+
   note("修改宽度会等比例缩放整图。默认字体适用于未单独指定字体的文字。"))+
   block("共享字号",'<div class="grid">'+Object.keys(D.sizes).map(k=>field("size:"+k,k,D.sizes[k],.25,2,110)).join("")+'</div>'+note("字号以 pt 计。单独设置过的标签保留自己的字号。"))+
   block("角色颜色",note("改动同一颜色角色的全部对象。照片与热图保持原样。")+roles.map(k=>colorField("theme:"+k,D.colors[k],k)).join(""))+
   block("原始版本",elbutton("restore","History","恢复打开时的版本","","outline full"))
}
function alignmentControls(){
 return btns([["align:l","AlignStartVertical","左对齐"],["align:x","AlignCenterVertical","水平居中"],["align:r","AlignEndVertical","右对齐"],["align:t","AlignStartHorizontal","顶部对齐"],["align:y","AlignCenterHorizontal","垂直居中"],["align:b","AlignEndHorizontal","底部对齐"]])+
 (sel.length>2?'<div class="grid">'+elbutton("space:x","AlignHorizontalDistributeCenter","横向等距","","control small")+elbutton("space:y","AlignVerticalDistributeCenter","纵向等距","","control small")+'</div>':"")
}
function objectActions(n){
 return block("",btns([["front","BringToFront","移到上层"],["back","SendToBack","移到下层"],["copy","Copy","复制选中对象"],["lock",n.locked?"LockOpen":"Lock",n.locked?"解锁":"锁定"],["delete","Trash2","删除"]]))
}
function multiProps(){
 const members=sel.map(active);
 const allLabel=members.every(n=>n.kind==="label");
 const allShape=members.every(n=>["grid","rect","dot","encoder","vector"].includes(n.kind));
 let s=block("",`<h2>已选中 ${sel.length} 个对象</h2>`+note("拖动统一移动，方向键微调。居中对齐以首个选中的对象为基准。"));
 if(members.every(n=>n.kind!=="link"&&!n.locked))s+=block("对齐与分布",alignmentControls());
 if(allLabel)s+=block("统一修改文字",inputSelect("multi:font",members[0].font||D.font,fontList(),"多选字体")+field("multi:size","字号",getsize(D,members[0].size??"body"),.25,2,120)+colorField("multi:color",members[0].color||"#000000","文字",true));
 if(allShape)s+=block("统一填色",colorField("multi:fill",members[0].fill||"#FFFFFF","填充",true));
 s+=block("已选图层",members.map(n=>`<button class="linkrow" data-pick="${h(n.id)}">${icon(kindIcon[n.kind])}<span>${h(titleOf(n))}</span></button>`).join(""));
 return s+(sampleable()?block("",styleControls()):"")+objectActions(members[0])
}
function textControls(n,p,ov){
 const isSub=!!part, role=isSub?part.slice(0,3):"";
 const currentSize=isSub?p.size:getsize(D,n.size??"body");
 const isBold=isSub?p.bold:!!n.bold, isItalic=isSub?p.italic:!!n.italic;
 const content=`<textarea rows="2" data-field="text" spellcheck="false" aria-label="文字内容">${h(isSub?(ov.text??p.text):labelValue(n))}</textarea>`;
 let str=content;
 if(!part&&n.text.includes("\n"))str+=field("leading","行距倍数",n.leading??1.22,.05,.8,3);
 if(!part)str+=`<div class="row">${elbutton("format:italic","Italic","斜体","将选中文字标为数学变量","small control")}${elbutton("format:sub","Subscript","下标","将选中文字变为下标","small control")}${elbutton("format:sup","Superscript","上标","将选中文字变为上标","small control")}</div>`;
 if(!part&&(/}\^\{|}_\{/.test(n.text)||n.stack_scripts))str+=checkField("stack_scripts","上下标对齐",!!n.stack_scripts);
 str+=inputSelect("font",ov.font||n.font||D.font,fontList(),"字体");
 str+='<div class="row">'+field("size","字号",currentSize,.25,2,150)+elbutton("toggle:bold","Bold","","加粗","control "+(isBold?"on":""))+elbutton("toggle:italic","Italic","","斜体","control "+(isItalic?"on":""))+'</div>';
 if(!part)str+=btns([["justify:start","AlignLeft","以左端为锚点",n.align==="start"],["justify:middle","AlignCenter","以中心为锚点",!n.align||n.align==="middle"],["justify:end","AlignRight","以右端为锚点",n.align==="end"]]);
 str+=colorField("color",isSub?p.color:(n.color||"#000000"),"文字颜色",true);
 if(!part&&n.parent)str+='<div class="row">'+elbutton("follow:x","AlignCenterVertical","对齐父级中心","让文字与关联模块的中心横坐标一致","linklike")+elbutton("follow:y","AlignCenterHorizontal","垂直居中","","linklike")+'</div>';
 return block(isSub?"局部文字":"文字与公式",str)
}
function sampleOwner(n){
 if(n?.kind!=="dot"||!n.parent||n.align_to?.x||n.align_to?.y)return null;
 const ref=active(n.parent);return ref?.kind==="image"?ref:null
}
function samplePanel(n){
 if(n.kind==="image"){
    const marks=D.nodes.filter(a=>sampleOwner(a)===n);
    return block("取样定位",elbutton("placeSample","Target","添加定位点","在图像中心添加一个可移动的定位点","outline full")+
       marks.map(m=>'<button class="linkrow" data-pick="'+h(m.id)+'">'+icon("Dot")+'<span>'+h(titleOf(m))+'</span></button>').join(""))
 }
 const ref=sampleOwner(n);
 if(!ref)return "";
 const u=50+100*(n.x||0)/ref.w,v=50+100*(n.y||0)/ref.h;
 return block("图内定位",'<div class="grid">'+field("sampleU","横向 %",u,.1,0,100)+field("sampleV","纵向 %",v,.1,0,100)+'</div>'+
 note(u<0||v<0||u>100||v>100?"点已移出图像边界，请核对取样位置。":"从左上角起算。可直接拖点，或填写图像宽高的百分比。"))
}
function shapeControls(n,p){
 let str="";
 if(part)return block("单独设置",colorField(p.fill?"fill":"stroke",p.fill||p.stroke,p.fill?"局部填充":"局部边线",true)+elbutton("clearPart","RotateCcw","恢复该部件默认样式","","linklike"));
 if(n.kind==="vector"){
    if(n.marks.some(m=>(m.fill??"@fill")==="@fill"||m.stroke==="@fill"))str+=colorField("fill",n.fill||"#507C99","基础色",true);
    if(n.marks.some(m=>m.fill==="@accent"||m.stroke==="@accent"))str+=colorField("highlight",n.highlight||"#E58B5B","强调色",true);
    if(n.marks.some(m=>m.fill==="@stroke"||m.stroke==="@stroke"))str+=colorField("stroke",n.stroke||"#203442","轮廓色",true);
    return block("插图配色",str+note(n.marks.length+" 个图元。双击可调整单个点、面或线。局部改色保留到恢复默认样式。"))
 }
 str+=colorField("fill",n.fill||"#ffffff",n.kind==="grid"?"基础色":"填充",true);
 if(n.kind==="grid"&&n.selected?.length)str+=colorField("highlight",n.highlight||n.fill,"采样行");
 str+='<div class="row" style="justify-content:space-between">'+checkField("outline","描边",!!n.stroke)+checkField("shade","阴影",!!n.shadow)+'</div>';
 if(n.stroke)str+='<div class="grid">'+colorField("stroke",n.stroke,"边线")+field("lw","线宽",n.lw??.5,.1,.1,8)+'</div>';
 if(n.shadow)str+=colorField("shadow",n.shadow,"阴影色")+'<div class="grid">'+field("liftX","偏移 X",n.lift?.[0]??1.4,.25,-15,15)+field("liftY","偏移 Y",n.lift?.[1]??1.6,.25,-15,15)+'</div>';
 if(n.kind==="grid"){
   str+='<div class="grid">'+field("rows","行数",n.rows||4,1,1,48)+field("cols","列数",n.cols||4,1,1,48)+field("gap","间距",n.gap??.55,.1,0,10)+field("layers","层数",n.layers||1,1,1,8)+'</div>';
   if(n.layers>1)str+=colorField("back",n.back||n.fill,"后层色");
 }
 return block("外观",str)
}
function lineControls(n){
 const is=n.kind==="link";
 let s=colorField("stroke",n.stroke||"#243747","线条",true)+
 '<div class="grid">'+field("lw","线宽",n.lw??.8,.1,.1,10)+field("arrow","箭头",n.arrow??(is?3.4:0),.25,0,30)+'</div>'+checkField("dash","虚线",!!n.dash);
 if(n.fill)s+=colorField("fill",n.fill,"填充");
 if(is){
  s+=inputSelect("route",n.via?.length?"custom":n.route||"direct",[...(n.via?.length?[["custom","保留原拐点"]]:[]),["direct","直线"],["x","横向折线"],["y","纵向折线"],["hv","先横后竖"],["vh","先竖后横"]],"连接方式");
  s+=elbutton("reverse","ArrowLeftRight","交换起点和终点","","control full");
  s+=subhead("起点与终点");
  for(const k of ["a","b"]){
   const id=n[k].split(".")[0].split("--")[0];
   s+=`<button class="linkrow" data-pick="${h(id)}">${icon("Link2")}<span>${h(titleOf(active(id)))} · ${h(n[k].split(".")[1])}</span></button>`
  }
  s+=note("拖动端点到其他对象，可重新连接。")
 }
 return block("连线样式",s)
}
function showProps(){
 all("nav button").forEach(b=>b.classList.toggle("active",b.dataset.tab===tab));
 let html="", n=chosen();
 const priorKey=pane;pane=[tab,sel.join("|"),part,comparing].join(".");
 if(comparing)html=block("原稿对照",note("正在查看打开时的版本。退出后保留刚才的修改。")+elbutton("compare","Pencil","返回编辑","","primary full"));
 else if(tab==="check")html=issueList()+inspectorPanel()+changesList()+block("画布概况",reviewButton()+note(`${current.nodes.length} 个对象组 · ${current.nodes.filter(n=>n.kind==="image").length} 张独立图片`)+note("导出 PDF 按实际栏宽排版。公式与文字保持矢量，真实图片使用原分辨率。"));
 else if(tab==="paper")html=manuscriptPanel();
 else if(tab==="theme")html=block("我的风格",elbutton("styles","Save","保存或套用风格","管理本地样式，不保存论文内容","outline full"))+themeSettings();
 else if(!sel.length||!n)html=block("编辑画布",note("单击选中对象，拖动即可移动。双击文字可直接输入，双击矩阵可单独改一格。文字遮住格子时用 Alt 双击，或右击选择下层。")+elbutton("layers","Layers2","从图层查找","","outline full"))+block("常用操作",shortcuts().slice(0,5).join(""))+block("交付文件",note("保存编辑版可保留修改并继续编辑。顶部三个导出按钮分别生成独立 Python、SVG 和 PDF。"));
 else if(sel.length>1)html=multiProps();
 else{
   const g=geom(n.id), p=part?g.parts.find(i=>i.part===part):null, ov=part?(n.parts?.[part]||{}):{};
   const headline=`<div class="row"><span class="kind">${icon(kindIcon[n.kind])}</span><div class="title"><h2 title="${h(titleOf(n))}">${h(titleOf(n))}</h2><div class="id">${h(kindName[n.kind])} · ${h(n.id)}</div></div>${elbutton("lock",n.locked?"Lock":"LockOpen","",n.locked?"解锁":"锁定","titlebtn")}</div>`;
   const parts=Object.keys(g.partbox).filter(k=>!["shadow","frame"].includes(k));
   const granular=n.kind==="vector"||n.kind==="grid"||(n.kind==="label"&&parts.length>1);
   let top=headline;
   if(granular){
     top+=segment([["whole","整体"],["detail",n.kind==="grid"?"单格":n.kind==="vector"?"图元":"文字分段"]],part?"detail":"whole");
     if(part){
       const title=k=>n.kind==="vector"?k:k.startsWith("r")&&n.kind==="grid"?k.replace(/^r(\d+)c(\d+)$/,"第 $1 行 · 第 $2 列"):k+"   "+(g.parts.find(t=>t.part===k)?.text||"");
       top+=inputSelect("which",part,parts.map(k=>[k,title(k)]),"选择部件")
     }
   }
   if(!n.locked)top+=styleControls();
   html=block("",top+traceButton(n)+selectionEvidence());
   if(n.locked)html+=block("对象已锁定",note("解锁后可以移动和修改该对象。"));
   else{
    if(n.kind!=="link"){
     let s=part?field("dx","偏移 X",ov.dx||0,.25)+field("dy","偏移 Y",ov.dy||0,.25):
            field("worldX","X",g.x,.25)+field("worldY","Y",g.y,.25);
     if(!part&&n.w&&n.h)s+=field("w","宽",n.w,.5,.25,3500)+field("h","高",n.h,.5,.25,3500);
     const lens=!part&&n.w&&n.h&&["image","vector","grid","encoder"].includes(n.kind);
     const controls=lens?'<div class="row lensControls"><span>保持字号</span><span class="push"></span>'+
          [90,110,125].map(m=>elbutton("lens:"+m,"",m+"%","预览等比调整至 "+m+"%，保持字号与线宽","outline")).join("")+'</div>':"";
     html+=block("位置"+(!part&&n.w?"与尺寸":""),'<div class="grid">'+s+'</div>'+controls,'<small>pt</small>')
    }
    if(!part)html+=samplePanel(n);
    if(n.kind==="label")html+=textControls(n,p,ov);
    else if(["path","link"].includes(n.kind))html+=lineControls(n);
    else if(n.kind==="image")html+=block("图片来源",note(n.source)+elbutton("replace","Replace","替换图片（保持比例）","","outline full"));
    else if(n.frameGroup)html+=block("组合",note("拖动边角可以缩放整体。按住 Alt 单击可深入调整子对象。")+elbutton("plan:ungroup","Boxes","取消组合","","full outline"));
    else html+=shapeControls(n,p);
    const children=D.nodes.filter(x=>x.parent===n.id&&x.kind==="label");
    if(children.length&&!part)html+=block("跟随文字",children.map(c=>`<button class="linkrow" data-pick="${h(c.id)}">${icon("Type")}<span>${h(labelValue(c))}</span><span class="push"></span>${icon("ChevronRight")}</button>`).join(""));
    if(n.parent&&!part)html+=block("关联对象",`<button class="linkrow" data-pick="${h(n.parent)}">${icon("Link2")}<span>${h(titleOf(active(n.parent)))}</span></button>`+elbutton("detach","Link2Off","解除跟随","","linklike"));
    if(!n.parent&&!part&&n.kind==="label")html+=block("跟随对象",inputSelect("parent","",[["","选择模块…"],...D.nodes.filter(d=>d.id!==n.id&&!["label","link"].includes(d.kind)).map(d=>[d.id,titleOf(d)])],"跟随对象"));
    if(part&&n.kind==="label")html+=block("",elbutton("clearPart","RotateCcw","恢复该分段默认样式","","linklike"));
    if(!part)html+=objectActions(n)
   }
 }
 const scroll=props.scrollTop;props.innerHTML=html;props.scrollTop=priorKey===pane?scroll:0;
}


function scalePaper(mm){
 const factor=mm*72/25.4/D.width;
 if(!Number.isFinite(factor)||factor<=0)return;
 const mul=v=>roundPt(v*factor), both=v=>v.map(mul);
 for(const key in D.sizes)D.sizes[key]=mul(D.sizes[key]);
 for(const d of D.nodes){
   if(["rect","dot","encoder","grid"].includes(d.kind)){
     d.lw??=.5;if(d.shadow)d.lift??=[1.4,1.6];
     if(d.kind==="grid"){d.step??=1.7;d.gap??=.55}
   }
   if(d.kind==="link"||d.kind==="path"){d.lw??=.8;d.arrow??=d.kind==="link"?3.4:0;if(d.kind==="link")d.gap??=1.2}
   for(const item of [d,...Object.values(d.parts||{})]){
    for(const k of ["x","y","w","h","lw","arrow","gap","max_w","dx","dy","size","step"])if(typeof item[k]==="number")item[k]=mul(item[k]);
    for(const k of ["lift","a_offset","b_offset","gap"])if(Array.isArray(item[k]))item[k]=both(item[k]);
    for(const k of ["via","points"])if(item[k])item[k]=item[k].map(both);
    for(const a of Object.values(item.align_to||{}))a[1]=mul(a[1])
   }
 }
 D.width=mul(D.width);D.height=mul(D.height)
}
function targetOf(n,sub=part){
 if(!sub)return n;
 n.parts??={};n.parts[sub]??={};return n.parts[sub]
}
function shiftGroup(n,dx,dy){
 if(n.locked||n.kind==="link")return;
 for(const [axis,delta] of [["x",dx],["y",dy]]){
  if(!delta)continue;
  if(n.align_to?.[axis])n.align_to[axis][1]=roundPt(n.align_to[axis][1]+delta);
  else n[axis]=roundPt((n[axis]||0)+delta)
 }
}
function setProp(key,val,restyle=true){
 if(key==="which"){part=val;prevPart=val;drawSelection();showProps();refreshAssistant();return}
 const n=chosen();
 if((key==="cols"||key==="rows")&&n&&val<(n[key]||4)){
   const attached=D.nodes.filter(d=>d.kind==="link").flatMap(x=>[x.a,x.b]).filter(p=>p.startsWith(n.id+"--r"));
   const affected=attached.some(s=>{const m=s.match(/--r(\d+)c(\d+)\./);return m&&Number(m[key==="cols"?2:1])>val});
   if(affected){toast("有连线连接到将被移除的格子，请先调整连线。");showProps();return}
 }
 transaction(()=>{
   if(key==="paperWidth"){scalePaper(val);return}
   if(key==="themeFont"){D.font=val;return}
   if(key.startsWith("theme:")){D.colors[key.slice(6)]=val;return}
   if(key.startsWith("size:")){D.sizes[key.slice(5)]=val;return}
   if(key.startsWith("multi:")){for(const id of sel)if(!active(id).locked)active(id)[key.slice(6)]=val;return}
   if(!n||n.locked)return;
   const over=targetOf(n);
   if(["worldX","worldY"].includes(key)){
     const g=geom(n.id);shiftGroup(n,key==="worldX"?val-g.x:0,key==="worldY"?val-g.y:0);return
   }
   if(key==="sampleU"||key==="sampleV"){
     const pic=sampleOwner(n);if(!pic)return;
     const horizontal=key==="sampleU";
     n[horizontal?"x":"y"]=(Math.max(0,Math.min(100,val))/100-.5)*(horizontal?pic.w:pic.h);
     return
   }
   if(key==="shade"){n.shadow=val?"#CBD3D9":null;return}
   if(key==="outline"){n.stroke=val?"#526A7A":null;return}
   if(key==="liftX"||key==="liftY"){n.lift??=[1.4,1.6];n.lift[key==="liftX"?0:1]=val;return}
   if(key==="route"){
     if(val!=="custom"){n.route=val;delete n.via}
     return
   }
   if(key==="parent"){
     if(!val||val===n.id)return;
     const g=geom(n.id),z=geom(val);n.x=roundPt(g.x-z.x);n.y=roundPt(g.y-z.y);n.parent=val;delete n.align_to;return
   }
   if(["cols","rows","layers"].includes(key)){
     val=Math.max(1,Math.round(val));
     if(key==="rows"&&n.selected)n.selected=n.selected.filter(i=>i<=val)
   }
   if(key==="text"){
      val=val.replace(/\r\n?/g,"\n").replace(/\t/g," ");
      if(part)val=val.replace(/\n/g," ");
      if(!part&&n.parts){
         if(val===labelValue(n))return;
         for(const a of Object.values(n.parts))delete a.text
      }
   }
   if((key==="w"||key==="h")&&n.w&&n.h&&!part){
      const scale=val/n[key];if(Math.abs(scale-1)<.000001)return;
      if(n.frameGroup||n.kind==="image"||n.kind==="dot")resizeModule(n,scale,scale,true);
      else resizeModule(n,key==="w"?scale:1,key==="h"?scale:1,false);
      return
   }
   over[key]=val
 },sel.join("|")+":"+part+":"+key,restyle);
 if(key==="paperWidth")fit(1)
}
function readField(t,commit){
 const key=t.dataset.field;if(!key||comparing)return;
 let value=t.type==="checkbox"?t.checked:t.value;
 if(t.type==="number"){
  if(t.value===""||!Number.isFinite(Number(value))){if(commit)showProps();return}
  value=Number(value);
  if(!commit&&(value<Number(t.min)||value>Number(t.max)))return;
  value=Math.max(Number(t.min),Math.min(Number(t.max),value));
  if(key==="paperWidth"&&!commit)return
 }
 if(t.classList.contains("hex")){
   value=value.trim().toUpperCase().replace(/^#/,"");
   if(!/^[A-F0-9]{6}$/.test(value)){if(commit)showProps();return}
   value="#"+value;
 }
 if(t.type==="color"||t.classList.contains("hex")){
    const cb=t.closest(".colorbox");
    cb.querySelector(t.type==="color"?".hex":"input[type=color]").value=value;
 }
 setProp(key,value,commit);
 if(commit)showProps()
}
props.addEventListener("input",e=>{
 const t=e.target;if(t.tagName==="SELECT"||t.type==="checkbox"||e.isComposing)return;
 readField(t,false)
});
props.addEventListener("change",e=>{
 const t=e.target;
 // Keep the mouse target stable when finishing a text edit with a click.
 if(t.tagName==="TEXTAREA"||t.classList.contains("hex")){readField(t,false);return}
 readField(t,true)
});
props.addEventListener("keydown",e=>{
 if(e.key==="Enter"&&!e.isComposing&&e.target.dataset.field&&!(e.target.tagName==="TEXTAREA"&&e.shiftKey)){e.preventDefault();readField(e.target,true)}
});
function panelAction(a){
 const [op,mode]=a.split(":");const n=chosen();if(!n)return;
 if(op==="lens"){try{previewMagnify(n,Number(mode))}catch(err){toast(err.message,5200)}return}
 if(op==="placeSample"&&n.kind==="image"&&!n.locked){
   const d=roundPt(Math.max(2,Math.min(6,Math.min(n.w,n.h)*.11)));
   addNode({kind:"dot",id:newId("site_"),alias:"取样点 "+(1+D.nodes.filter(a=>sampleOwner(a)===n).length),
            parent:n.id,w:d,h:d,x:0,y:0,fill:"#C13654",stroke:"#FFFFFF",lw:.82});
   return
 }
 if(op==="whole"){part="";drawSelection();showProps();refreshAssistant();return}
 if(op==="detail"){
   const k=Object.keys(geom(n.id).partbox);
   part=k.includes(prevPart)&&!["shadow","frame"].includes(prevPart)?prevPart:k.find(x=>x.startsWith("r")||x.startsWith("sub"))||k[0];drawSelection();showProps();refreshAssistant();return
 }
 if(op==="toggle"){
   const p=part?geom(n.id).parts.find(o=>o.part===part):n;
   setProp(mode,!p[mode]);return
 }
 if(op==="justify"){setProp("align",mode);return}
 if(op==="format"){
   const t=q("textarea",props);if(!t)return;
   const a=t.selectionStart,b=t.selectionEnd,u=t.value.slice(a,b)||(mode==="italic"?"x":"m");
   const insert=mode==="italic"?"*"+u+"*":(mode==="sub"?"_":"^")+"{"+u+"}";
   setProp("text",t.value.slice(0,a)+insert+t.value.slice(b));
   const t2=q("textarea",props);t2.focus();t2.setSelectionRange(a+insert.length,a+insert.length);return
 }
 if(op==="align"||op==="space"){arrange(op,mode);return}
 transaction(()=>{
   if(a==="lock"){const locked=!n.locked;for(const id of sel)active(id).locked=locked;return}
   if(n.locked)return;
   if(a==="clearPart"){if(n.parts)delete n.parts[part]}
   if(op==="follow"&&n.parent){n[mode]=0;if(n.align_to)delete n.align_to[mode]}
   if(a==="detach"){n.x=geom(n.id).x;n.y=geom(n.id).y;delete n.parent;delete n.align_to}
   if(a==="reverse"){
      [n.a,n.b]=[n.b,n.a];
      [n.a_offset,n.b_offset]=[n.b_offset||[0,0],n.a_offset||[0,0]];
      if(n.via)n.via.reverse();if(Array.isArray(n.gap))n.gap.reverse();
      if(["hv","vh"].includes(n.route))n.route=n.route==="hv"?"vh":"hv"
   }
   if(a==="front"||a==="back"){
     const list=members(sel,false),temp=D.nodes.filter(m=>list.includes(m.id)),other=D.nodes.filter(m=>!list.includes(m.id));
     D.nodes=a==="front"?other.concat(temp):temp.concat(other)
   }
 })
}


let styleClipboard=null;
function styleTarget(n,fragment=""){
 if(!n)return null;
 const p=fragment?geom(n.id)?.parts.find(v=>v.part===fragment):null;
 if(fragment&&!p)return null;
 if(n.kind==="image")return null;
 if(n.kind==="label"){
   const o=fragment?n.parts?.[fragment]:n;
   return {type:"label",keys:["size","bold","italic","font","color"],data:{
    size:o?.size??(p?p.size:n.size??"body"),bold:o?.bold??p?.bold??!!n.bold,
    italic:o?.italic??p?.italic??!!n.italic,font:o?.font??n.font??D.font,color:o?.color??n.color??"#000000"
   }}
 }
 if(n.kind==="path"||n.kind==="link"){
    const keys=["lw","stroke","arrow","dash"];
    return {type:"line",keys,data:{lw:n.lw??.8,stroke:n.stroke??"#243747",arrow:n.arrow??(n.kind==="link"?3.4:0),dash:!!n.dash}}
 }
 if(p)return {type:"fill",keys:["fill"],data:{fill:p.fill||"#FFFFFF"}};
 const keys=n.kind==="vector"?["fill","highlight","stroke"]:["fill","stroke","lw","shadow","lift"];
 return {type:"fill",keys,data:Object.fromEntries(keys.filter(k=>n[k]!=null).map(k=>[k,n[k]]))}
}
function sampleable(){
 return styleClipboard&&sel.some(k=>!active(k)?.locked&&styleTarget(active(k),part)?.type===styleClipboard.type)
}
function styleControls(){
 const sampleOK=sel.length===1&&styleTarget(chosen(),part);
 const applyOK=sampleable();
 if(!sampleOK&&!applyOK)return "";
 return '<div class="row styleTools">'+(sampleOK?elbutton("copyStyle","Pipette","复制样式","复制外观，保留文字和位置 · Alt Ctrl / ⌥ ⌘ C","small control"):"")+
 (applyOK?elbutton("pasteStyle","PaintBucket","应用样式","应用已复制的外观 · Alt Ctrl / ⌥ ⌘ V","small control"):"")+'</div>'
}
function copyStyle(){
 const x=sel.length===1&&styleTarget(chosen(),part);
 if(!x){toast("选中一个图形、标签、格子或连线来复制样式。");return}
 styleClipboard=copy(x);showProps();toast("样式已复制，选中同类对象后点「应用样式」。")
}
function pasteStyle(){
 if(!sampleable()){toast("先复制一个同类对象的样式。");return}
 let nApplied=0;
 transaction(()=>{
  for(const id of sel){
   const n=active(id),to=styleTarget(n,part);
   if(n.locked||!to||to.type!==styleClipboard.type)continue;
   const obj=targetOf(n);
   for(const k of to.keys)if(styleClipboard.keys.includes(k)){
     if(k in styleClipboard.data)obj[k]=copy(styleClipboard.data[k]);else delete obj[k]
   }
   ++nApplied
  }
 });
 toast("已更新 "+nApplied+" 个对象的样式")
}


function changesList(){
 const changes=Object.entries(editReport(false)),already=Object.keys(payload.authorEdits||{}).length;
 const labels={overview:"审读信息",caption:"图注",x:"横坐标",y:"纵坐标",w:"宽",h:"高",width:"画布宽度",height:"画布高度",name:"文件名",size:"字号",text:"文字",fill:"填色",font:"字体",shadow:"阴影",lw:"线宽",stroke:"描边",color:"文字颜色",bold:"加粗",italic:"斜体",locked:"锁定",hidden:"可见性",file:"图像",a:"起点",b:"终点",parent:"跟随对象","$order":"图层顺序","$added":"新增","$removed":"删除"};
 const content=changes.map(([id,fields])=>{
  const n=active(id),name=n?titleOf(n):id==="$document"?"全图":id;
  const info=fields.map(k=>k.split(".").map(t=>labels[t]||t).join(" › ")).join("、");
  return `<button class="linkrow" ${n?'data-pick="'+h(id)+'"':"disabled"}>${icon("Pencil")}<span style="white-space:normal;overflow-wrap:anywhere">${h(name)}<br><small>${h(info)}</small></span></button>`
 }).join("");
 return block("本次修改 · "+changes.length,content+
   note("保存编辑版时随图记录改过的对象和属性，方便后续接手。"+(already?"已有 "+already+" 条手改记录。":"")))
}
