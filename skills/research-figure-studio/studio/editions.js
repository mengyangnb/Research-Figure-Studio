// Composition views are made from the current native objects, never screenshots.
const compositionProps=new Set("x y w h step align_to align route via a b a_offset b_offset gap fill stroke shadow color lw lift bold italic".split(" "));
function previewDoc(doc,where){
 const scene=render_model(doc,fonts),out=document.createElementNS(ns,"svg");
 out.setAttribute("viewBox",[0,0,doc.width,doc.height].join(" "));
 out.setAttribute("aria-label","构图预览");
 out.setAttribute("role","img");out.setAttribute("stroke-linejoin","round");
 out.style.fontKerning="none";out.style.fontVariantLigatures="none";
 out.innerHTML=doc.nodes.filter(n=>!n.hidden).map(n=>group_svg(scene.groups[n.id],fonts,images,true)).join("");
 for(const el of all("[id]",out))el.removeAttribute("id");
 where.replaceChildren(out);return scene
}
function articleMeasure(doc,scene){
 const problems=layout_review(doc,scene),list=problems.filter(t=>["glyph","anchor","bounds","hidden","touch","wire","short"].includes(t[1]));
 return {problems,hard:list}
}
function applyFrame(doc,idx,scope=null){
 const trial=copy(doc),data=trial.editions,f=data.frames[idx];
 if(data.schema!==1||!f||data.width!==doc.width||doc.publication?.at)throw Error("先返回生成三稿时的通栏宽度。");
 if(!(f.height>0&&f.height<20000))throw Error("构图高度不合法。");
 const map=new Map(trial.nodes.map(t=>[t.id,t]));
 for(const [id,fields] of Object.entries(f.fields)){
    const n=map.get(id);
    if(!n)throw Error("原有对象已删除，请根据最新一稿重建候选。");
    if(scope&&!scope.has(id))continue;
    for(const [k,v] of Object.entries(fields)){
       if(!compositionProps.has(k))throw Error("候选含不支持的改动。");
       if(k==="a"||k==="b"){
         if(n.kind!=="link"||typeof v!=="string"||n[k].split(".")[0]!==v.split(".")[0])throw Error("端点已改接，原构图不会覆盖新连线。")
       }
       if(v===null)delete n[k];else n[k]=copy(v)
    }
    if(n.kind==="image"&&Math.abs(n.w/n.h-images[n.file].w/images[n.file].h)>.002)throw Error("候选会改变样本比例。")
 }
 if(!scope){
   trial.height=f.height;data.active=idx;
   if(trial.publication){
     const pub=trial.publication,src=new Map(doc.nodes.map(n=>[n.id,n]));
     for(const [id,fields] of Object.entries(f.fields)){
       for(const k in fields){
          if(!"x y w h step align_to align route via a b a_offset b_offset gap".split(" ").includes(k))continue;
          const pair=pub.fields[id]?.[k],small=pair?pair[1]:src.get(id)[k]??null;
          (pub.fields[id]??={})[k]=[map.get(id)[k]??null,small]
       }
     }
     pub.heights[0]=f.height
   }
 }
 return trial
}
function journalGuardForFrames(){
 const prior=editReport(),data=D.editions;
 if(!data)return bookFields(D,prior);
 const f=data.frames[data.active];
 for(const [id,fields] of Object.entries(f.fields)){
   if(prior[id])prior[id]=prior[id].filter(k=>!Object.hasOwn(fields,k)||JSON.stringify(fields[k])!==JSON.stringify(active(id)?.[k]??null))
 }
 return bookFields(D,prior)
}
function adoptFrame(next,scope=null,why="切换构图"){
 const before=JSON.stringify(D),base=D;
 const fresh=render_model(next,fonts),findings=articleMeasure(next,fresh),old=articleMeasure(base,activeScene);
 const bad=findings.hard.filter(t=>!old.hard.some(q=>JSON.stringify(t)===JSON.stringify(q)));
 if(bad.length){showDialog("未覆盖当前稿",note(why+"后出现 "+bad.length+" 处排版问题，已保留原稿。首处 "+bad[0].join(" · "))+
    popButton("dismiss","回到画布")+(D.editions?popButton("editions","返回构图对照"):""));return}
 if(scope&&next.nodes.every((n,i)=>JSON.stringify(n)===JSON.stringify(D.nodes[i]))){showDialog("这个局部已经一致",note("这两个区域的内部形状、样式与位置相同，主图无需修改。")+popButton("editions","返回构图对照"));return}
 const book=journalGuardForFrames();
 let delta;
 try{D=next;delta=editReport(false,base)}finally{D=base}
 const conflict=guardChanges(base,next,book,delta);
 const changed=checkReading(next,fresh).filter(v=>!checkReading(base,activeScene).includes(v));
 const finish=()=>{
    if(scope)journalUpdate(D,delta,why);
    remember(before);lastAiUndo="";$("dialog").close();paint();fit(1);scheduleSave();
    toast(why+"完成。可撤销或另存编辑版。")
 };
 if(conflict.length||scope||changed.length)decisionBox(before,next,delta,conflict,finish,why,changed);
 else{D=next;finish()}
}
function journalLocalMerge(idx,groupKey){
 // Borrow a module's internals, keeping its live centre. No boundary wire can change owner.
 const ids=new Set(D.editions.blocks[groupKey]||[]);
 if(!ids.size)throw Error("请先选择局部。");
 const trial=applyFrame(D,idx,ids),alt=render_model(trial,fonts),choices=trial.nodes.filter(n=>ids.has(n.id));
 function mid(g){
    const b=choices.filter(n=>n.kind!=="link").map(n=>g.groups[n.id].box);
    return center([Math.min(...b.map(v=>v[0])),Math.min(...b.map(v=>v[1])),Math.max(...b.map(v=>v[2])),Math.max(...b.map(v=>v[3]))])
 }
 const a=mid(activeScene),b=mid(alt),d=a.map((v,i)=>v-b[i]);
 for(const n of choices){
    if(n.kind==="link"){if(n.via)n.via=n.via.map(p=>p.map((v,i)=>roundPt(v+d[i])));continue}
    if(!n.parent)for(const [i,k] of ["x","y"].entries())if(!n.align_to?.[k])n[k]=roundPt((n[k]||0)+d[i])
 }
 const target=copy(D);
 // Only transfer actual local differences. Keep existing hand-tuned attributes elsewhere.
 const src=new Map(trial.nodes.map(n=>[n.id,n]));
 for(const n of target.nodes)if(ids.has(n.id)){
    const altN=src.get(n.id);
    for(const k of compositionProps){
      if(JSON.stringify(altN[k])===JSON.stringify(n[k]))continue;
      if(typeof n[k]==="number"&&typeof altN[k]==="number"&&Math.abs(altN[k]-n[k])<.004)continue;
      if(k in altN)n[k]=altN[k];else delete n[k]
    }
 }
 adoptFrame(target,ids,"借用局部")
}
function replaceView(index,scope){
 try{const next=applyFrame(D,index);adoptFrame(next,scope)}catch(e){toast(e.message,5000)}
}
function atlasNote(data,category){
 const custom=data&&data.profile&&category===data.category;
 const p=custom?data.profile:STUDIO_ATLAS.groups[category];
 if(!p?.ranges)return note("暂无此领域的统计。");
 const pct=z=>Math.round(z*100)+"%";
 const ratio=z=>Number(z).toFixed(2);
 const item=(name,key,show)=>{
    const [q,m,r]=p.ranges[key];
    return '<div><small>'+name+'</small><b>'+h(show(m))+'</b><span>'+h(show(q))+' – '+h(show(r))+'</span></div>'
 };
 return '<div class="atMeasures">'+item("宽高比","ratio",ratio)+item("近白面积","white",pct)+item("显色面积","color",pct)+item("深色面积","ink",pct)+'</div>'+
 note((custom?data.venue:STUDIO_ATLAS.venue)+" · "+p.n+" 张参考图的中位数及中间 50% 范围。颜色区间可以重合，照片和热图会改变测量。请优先保留科学信息。")
}
function openEditions(){
 const data=D.editions;
 const category=data?.category||"all",categories=[...new Set([category,...Object.keys(STUDIO_ATLAS.groups)])];
 const prof='<div class="atHead"><b>领域参考</b><select id="atlasSelect" aria-label="参考领域">'+categories.map(k=>'<option value="'+h(k)+'">'+h(STUDIO_ATLAS.labels[k]||k)+'</option>').join("")+'</select><span class="push"></span><small>当前宽高比 '+(D.width/D.height).toFixed(2)+'</small></div><div id="atlasReading">'+atlasNote(data,category)+'</div>';
 function attach(){$("atlasSelect").onchange=e=>{$("atlasReading").innerHTML=atlasNote(data,e.target.value)}}
 if(!data?.frames?.length){
    panelWide("领域画法",prof+note("这份工程没有备选构图。为完整总览生成三稿时，可在这里对比并借用局部。")+popButton("design","按机制查找画法","直接插入可编辑部件","Waypoints"));attach();return
 }
 const bad=data.width!==D.width||D.publication?.at;
 if(bad){
   showDialog("返回构图宽度",note("当前是另一种印刷尺寸。恢复到 "+data.width+" pt 再比较三种构图。此操作可以撤销。")+'<button id="returnToFrames" class="primary full">恢复通栏并对照</button>');
   $("returnToFrames").onclick=()=>{
      $("dialog").close();
      if(commitPlan(()=>{
       if(D.autoPlan)restoreFlow();
       if(D.publication?.at)setProfile("wide",data.width*25.4/72);
       if(D.width!==data.width)scalePaper(data.width*25.4/72);
       if(Math.abs(D.width-data.width)<.001)D.width=data.width;
      },"已恢复原始构图宽度"))openEditions()
   };return
 }
 const focus=Object.keys(data.blocks).find(k=>data.blocks[k].includes(sel[0]));
 const rows=data.frames.map((f,i)=>{
    const flags=(i===data.active?'<small class="edTag">当前</small>':'')+(i===data.selection?'<small class="edTag chosen">初选</small>':"");
    return '<article class="edChoice '+(i===data.active?'isLive':'')+'"><div class="edTop"><strong>'+h(f.name)+'</strong>'+flags+'</div>'+
     '<button class="edSample" data-detail="'+i+'" aria-label="放大第 '+(i+1)+' 稿"></button>'+
     '<p>'+h(f.why)+'</p><div class="edNumbers" id="edNum'+i+'"></div><div class="row"><button class="outline" data-take="'+i+'">借用局部</button><span class="push"></span><button class="primary" data-apply="'+i+'">'+(i===data.active?"恢复构图":"采用此稿")+'</button></div></article>'
 }).join("");
 const section=Object.keys(data.blocks).map(k=>'<option value="'+h(k)+'" '+(focus===k?'selected':'')+'>'+h(k)+'</option>').join("");
 let review="";
 const record=data.review;
 if(record?.scores)review='<section class="edReview"><b>封稿时的外部审读'+(record.rotated?' · 已轮换显示位置':'')+'</b><p>'+h(record.summary||'')+'</p>'+record.scores.map((v,j)=>'<span>'+["忠实","创新表达","精简","易读","审美"][j]+' '+h(v)+'</span>').join("")+'</section>';
 const panels=[];
 panelWide("构图对照",'<div id="storyTools"></div><div class="edGrid">'+rows+'</div><div class="edToolbar"><b>借用范围</b><select id="edScope" aria-label="选择要借用的局部">'+section+'</select><small>保留当前位置与跨区端点，只带回区内的差别。</small></div>'+
   note("初选依据 · "+data.reason+"。缩略图按当前文字与配色重绘，修改后请再读一遍。点击图面放大。")+review+prof);
 attach();
 for(const button of all("[data-detail]")){
    const i=Number(button.dataset.detail);
    try{
     const item=i===data.active?D:applyFrame(D,i);
     const s=previewDoc(item,button),m=articleMeasure(item,s),f=data.frames[i];
     const backwards=port_review(item,s),lines=flow_advice(item,s),cross=lines.filter(a=>a[0]==='cross').length;
     $("edNum"+i).textContent="排版提示 "+m.problems.length+"　·　交叉 "+cross+(lines.at(-1)?.[0]==='limit'?'+':'')+
        (backwards.length?"　·　反向端口 "+backwards.length:"")+"　·　"+Math.round(item.width)+" × "+Math.round(item.height)+" pt";
     panels.push({box:button,model:s,item});
     const warnings=checkReading(item,s);
     if(warnings.length){
       const line=document.createElement("div");line.className="traceCaution";
       line.textContent=warnings.join("。");$("edNum"+i).appendChild(line)
     }
     button.onclick=()=>{
        panelWide(f.name,'<div id="storyTools"></div><div id="edLarge"></div><div class="row"><button class="outline" id="edBack">返回对照</button><span class="push"></span><button class="primary" id="edSet">'+(i===data.active?'留在当前稿':'采用此稿')+'</button></div>');
        const scene=previewDoc(item,$("edLarge"));readingControls(data,[{box:$("edLarge"),model:scene,item}]);$("edBack").onclick=()=>openEditions();
        $("edSet").onclick=()=>i===data.active?$("dialog").close():replaceView(i)
     }
    }catch(e){button.textContent=e.message;for(const el of all("button",button.parentElement))el.disabled=true}
 }
 readingControls(data,panels);
 for(const el of all("[data-apply]"))el.onclick=()=>replaceView(Number(el.dataset.apply));
 for(const el of all("[data-take]"))el.onclick=()=>{try{journalLocalMerge(Number(el.dataset.take),$("edScope").value)}catch(e){toast(e.message,5000)}}
}

// The dotted cues are temporary guides inside the modal. Never add them to the exported scene.
function checkReading(candidate,scene){
 const hints=reading_review(candidate,scene,candidate.editions?.reading||[]);
 const words={noFill:"没有可比填色",differentInk:"同一标记填色不同",missing:"对象缺失",span:"标示范围可能未覆盖",far:"距范围线较远",jump:"跨越较远",back:"可能回读"};
 return hints.map(([name,type,id])=>name+" · "+words[type]+" "+id)
   .concat(port_review(candidate,scene).map(([k,kind,target,side])=>k+" · "+(side.startsWith("a")?"起点":"终点")+"折入 "+target))
}
function evidenceChanged(task,item,model){
 const lookup=new Map(item.nodes.map(n=>[n.id,n]));
 return (task.watch||[]).some(([id,fields])=>{
    const n=lookup.get(id.split("--")[0]);
    return !n||n.hidden||!reading_box(model,id).length||Object.entries(fields).some(([k,v])=>{
       const value=k==="a"||k==="b"?String(n[k]).split(".")[0]:n[k];
       return JSON.stringify(v)!==JSON.stringify(value)
    })
 })
}
function readingControls(data,subset){
 const cues=(data.reading||[]).filter(c=>c.path?.length||c.covers?.length);
 const picked=sel.map(id=>id+(part&&sel.length===1?"--"+part:"")).filter(id=>subset.every(p=>reading_box(p.model,id).length));
 if(picked.length)cues.push({name:"当前选区",path:picked,local:true});
 const root=$("storyTools");if(!root)return;
 root.innerHTML='<label for="storyPick">同步对读</label><select id="storyPick" aria-label="追踪对象"><option value="">原图</option>'+
    cues.map((t,i)=>'<option value="'+i+'">'+h(t.name)+'</option>').join("")+'</select><button class="outline" id="storyPrev" aria-label="上一步" disabled>←</button><span class="traceLabel" id="storyStep" aria-live="polite">按同一位置对照各稿</span><button class="outline" id="storyNext" aria-label="下一步" disabled>→</button><span id="storyID"></span>';
 if(!cues.length)root.replaceChildren();
 const options=document.createElement("div");options.className="proofModes";
 options.innerHTML=(cues.length?'<label><input type="checkbox" id="storyZoom"> 同倍率放大</label>':'')+
   '<label><input type="checkbox" id="storyMute"> 去文字</label>'+
   '<label><input type="checkbox" id="storyGray"> 灰度</label>';
 root.appendChild(options);
 const clearInk=inkPanel(options,subset,root);
 const track=installWitness(root,subset,i=>{at=i;show()});
 for(const k of ["storyMute","storyGray"])$(k).onchange=()=>{
    for(const {box} of subset){
      const svg=box.querySelector("svg");
      if(k==="storyGray")svg.style.filter=$(k).checked?"grayscale(1)":"";
      else for(const el of all("text",svg))el.style.visibility=$(k).checked?"hidden":""
    }
    track.refresh()
 };
 if(!cues.length)return;
 const problems=cues.filter(c=>c.test?.ask&&c.test?.show?.length);
 const quiz=document.createElement("div");quiz.className="evidenceQuiz";quiz.hidden=true;
 let test=-1,unfold=false;
 if(problems.length){
    const trial=document.createElement("button");trial.className="outline";trial.id="testStart";trial.textContent="读图自测";
    trial.setAttribute("aria-pressed","false");options.prepend(trial);root.append(quiz);
    quiz.innerHTML='<div class="quizPrompt"><b id="questionNumber"></b><span id="questionText"></span><div class="quizNav"><button class="primary" id="testReveal">看图上依据</button>'+
      (problems.length>1?'<button id="testMore" class="outline">下一题</button>':'')+'</div></div><p id="testAnswer" aria-live="polite"></p>';
    const toggle=()=>{
      const active=test>=0;
      clearInk();$("pressCheck").style.display=active?"none":"";

      trial.textContent=active?"返回对读":"读图自测";trial.setAttribute("aria-pressed",String(active));
      quiz.hidden=!active;unfold=false;
      for(const el of root.children)if(el!==quiz&&el!==options&&!el.classList.contains("inkLedger"))el.style.display=active?"none":"";
      $("storyZoom").parentElement.style.display=active?"none":"";
      for(const {box} of subset){
         const card=box.closest(".edChoice");
         if(card)for(const el of all(".edTop, p, .edNumbers, .row",card))el.style.display=active?"none":""
      }
      for(const selector of [".edReview",".edToolbar"])for(const el of all(selector,$("dialog")))el.style.display=active?"none":"";
      show()
    };
    trial.onclick=()=>{test=test<0?0:-1;toggle()};
    $("testReveal").onclick=()=>{unfold=!unfold;show()};
    if($("testMore"))$("testMore").onclick=()=>{test=(test+1)%problems.length;unfold=false;show()}
 }
 let at=0;
 function show(){
    const which=$("storyPick").value;
    const cue=which===""?null:cues[Number(which)],keys=cue?.path||cue?.covers||[];
    const task=test>=0?problems[test].test:null;
    const id=task?(unfold?task.show[0]:null):keys[at];
    if(task){
       $("questionNumber").textContent=(test+1)+" / "+problems.length;
       $("questionText").textContent=task.ask;
       $("testReveal").textContent=unfold?"收起答案":"看图上依据";
       const changed=subset.some(({item,model})=>evidenceChanged(task,item,model));
       $("testAnswer").hidden=!(unfold||changed);
       $("testAnswer").textContent=changed?"图上依据已改动或缺失，请重新核对作者原解。":"";
       if(unfold)$("testAnswer").textContent+=task.answer+(task.compare?.length?"　实线框为依据，虚线框为对照。":"")
    }
    $("storyPrev").disabled=at===0;$("storyNext").disabled=at>=keys.length-1;
    $("storyStep").textContent=id?(at+1)+" / "+keys.length:"按同一位置对照各稿";
    $("storyID").textContent=id&&!task?(cue.local?"当前选区　":cue.path?"读图位置　":"核对范围　")+id:"";
    const zoom=!task&&id&&$("storyZoom").checked;
    // Compare common physical regions without rescaling individual plans to look alike.
    let w=0,H=0;
    if(zoom)for(const {item,model} of subset){
       const b=reading_box(model,id);
       if(b.length){
         const span=Math.max(item.width*.23,b[2]-b[0]+item.width*.08,(b[3]-b[1]+item.width*.07)*1.58);
         w=Math.max(w,span);H=Math.max(H,span/1.58)
       }
    }
    let partial=false;
    for(const {box,model,item} of subset){
       const svg=box.querySelector("svg");if(!svg)continue;
       for(const g of all(".storyOverlay",svg))g.remove();
       const focus=zoom?reading_box(model,id):[];
       const frame=focus.length&&w>0?[.5*(focus[0]+focus[2]-w),.5*(focus[1]+focus[3]-H),w,H]:[0,0,item.width,item.height];
       svg.setAttribute("viewBox",frame.join(" "));
       // In a crop do not leave half an equation or part of a caption on screen.
       const groups=item.nodes.filter(n=>!n.hidden);
       groups.forEach((node,i)=>{
         if(node.kind!=="label")return;
         const b=model.groups[node.id].box;
         const off=b[0]<frame[0]||b[2]>frame[0]+frame[2]||b[1]<frame[1]||b[3]>frame[1]+frame[3];
         const affects=zoom&&off&&id.split("--")[0]!==node.id;
         if(affects&&b[2]>frame[0]&&b[3]>frame[1]&&b[0]<frame[0]+frame[2]&&b[1]<frame[1]+frame[3])partial=true;
         svg.children[i].style.display=affects?"none":""
       });
       if(!id)continue;
       for(const key of (task?[...(task.compare||[]),...task.show]:[...(cue.mark||[]),id])){
         const primary=task?task.show.includes(key):key===id;
         const bb=reading_box(model,key);
         if(!bb.length)continue;
         const k=Math.min(item.width,Math.max(frame[2],item.width*.51))/510;
         const radius=primary?Math.max(3*k,(8*k-Math.min(bb[2]-bb[0],bb[3]-bb[1]))*.5):1.7*k;
         for(const pair of [["#ffffff",3.8],["#b6224b",1.95]]){
            const node=document.createElementNS(ns,"rect");
            for(const [attr,value] of Object.entries({x:bb[0]-radius,y:bb[1]-radius,width:bb[2]-bb[0]+2*radius,height:bb[3]-bb[1]+2*radius,rx:1.8*k,fill:"none",stroke:pair[0],"stroke-width":pair[1]*k,"stroke-dasharray":primary?"none":(4*k)+" "+(2*k),"pointer-events":"none",class:"storyOverlay"}))node.setAttribute(attr,value);
            svg.appendChild(node)
         }
       }
    }
    track(task?null:cue,at);
   if(partial)$("storyID").textContent+="　·　裁切处的文字暂隐";
 }
 $("storyZoom").onchange=()=>{
   if($("storyPick").value===""&&$("storyZoom").checked){$("storyPick").value=String(picked.length?cues.length-1:0);at=0}
   show()
 };
 $("storyPick").onchange=()=>{at=0;if(!$("storyPick").value)$("storyZoom").checked=false;show()};
 $("storyPrev").onclick=()=>{if(at>0){at--;show()}};
 $("storyNext").onclick=()=>{at++;show()}
}
// Match editions.magnify for a single native subject. Work only on a proposal.
// Keep print sizes fixed and ask for confirmation before recording any change.
function previewMagnify(subject,pct){
 if(![90,110,125].includes(pct)||!["image","grid","encoder","vector"].includes(subject.kind)||part||subject.locked)
   throw Error("请选中可编辑的整个图元。");
 if(comparing||running)throw Error("请先结束当前操作。");
 const trial=copy(D),ids=new Set(childrenOf([subject.id])),mul=t=>Number((t*pct/100).toFixed(5));
 for(const n of trial.nodes){
   if(ids.has(n.id)){
     if(n.locked||["path","link"].includes(n.kind))throw Error("组内含锁定项或独立路径。请先核对它的位置。");
     if(Object.values(n.parts||{}).some(v=>["dx","dy","w","h"].some(k=>k in v)))
       throw Error("有单独移过或改过大小的局部。请先核对这些位置。");
     if(n.id!==subject.id)for(const axis of ["x","y"]){
       const dep=n.align_to?.[axis];
       if(dep){
         if(!ids.has(dep[0]))throw Error("有子对象与外部对齐，请先核对关系。");
         dep[1]=mul(dep[1])
       }else if(axis in n)n[axis]=mul(n[axis])
     }
     for(const dim of ["w","h"])if(dim in n)n[dim]=mul(n[dim]);
     if(n.kind==="grid"){n.gap=mul(n.gap??.55);if(n.layers>1)n.step=mul(n.step??1.7)}
   }
   if(n.kind==="link")for(const side of ["a","b"]){
     const field=side+"_offset";
     if(ids.has(owner(n[side]))&&n[field]){
       if(n.locked)throw Error("连线偏移已锁定，请先核对端点。");
       n[field]=n[field].map(mul)
     }
   }
 }
 adoptFrame(trial,ids,"等比调整至 "+pct+"%")
}
