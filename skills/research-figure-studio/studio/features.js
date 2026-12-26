// Keep presentation and scientific annotations separate from the drawing renderer.
function featureAction(a){
 if(a==="trace"){openTrace();return true}
 if(a==="editions"){openEditions();return true}
 if(a==="journal"){openJournal();return true}
 if(a==="design"){openDesigns();return true}
 if(a.startsWith("recipe:")){openDesigns(a.slice(7));return true}
 if(a.startsWith("evidence:")){evidenceAction(a);return true}
 if(a.startsWith("inspect:")){inspectorAction(a);return true}
 if(a==="styles"){openStyles();return true}
 if(a==="talk"){openTalk();return true}
 return false
}
function openDesigns(initial=""){
 const hints=D.designs||[];
 const query=initial||"";
 panelWide("按机制找画法",'<div class="kitTop"><input id="relationSearch" type="search" aria-label="搜索画法" placeholder="动作或关系，例如残差、双向预测、attention"><span id="relationCount"></span></div>'+
 '<div class="kitFilters" id="relationFilters">'+["",...new Set(FIGURE_DESIGNS.map(t=>t.group))].map(s=>'<button data-group="'+h(s)+'" aria-pressed="'+(!s)+'">'+h(s||"全部")+'</button>').join("")+'</div>'+
 '<div id="relations"></div><div class="row"><span class="note">点击缩略图插入可编辑示意，按实际方法核对算子。</span><span class="push"></span><select style="max-width:160px" id="kitMode" aria-label="插入位置"><option value="space">自动寻找空位</option><option value="click">下一次点击的位置</option></select></div>');
 const input=$("relationSearch"),list=$("relations");input.value=query;
 const tidy=s=>s.toLowerCase().replace(/[\s_.-]/g,"");
 let group="";
 const previews=new Map();
 function show(){
   const words=input.value.trim().split(/\s+/).map(tidy).filter(Boolean);
   const rows=FIGURE_DESIGNS.map(t=>{
     const lessons=Object.entries(FIGURE_READINGS).filter(([,v])=>v.recipes.includes(t.id));
     const hay=tidy([t.name,t.id,t.terms,t.layout,t.group,t.action,...t.kits,...lessons.flatMap(([id,z])=>[id,z.label])].join(" "));
     const matches=words.filter(w=>hay.includes(w)||w===tidy(t.id)).length;
     const score=(hints.includes(t.id)?8-hints.indexOf(t.id):0)+(words[0]===t.id?80:0)+matches*10;
     return {t,matches,score,lessons}
   }).filter(x=>(!group||group===x.t.group)&&(!words.length||x.matches>0)).sort((a,b)=>b.score-a.score);
   $("relationCount").textContent=rows.length+" 种";
   list.innerHTML=rows.map(({t,lessons})=>{
     const extra=lessons.length?'<details class="learnArt"><summary>前作画法 · '+lessons.length+'</summary>'+
         lessons.map(([id,v])=>'<p><b>'+h(v.label)+'</b>　<small>'+h(id)+'</small><br>'+h(v.lesson)+'</p><p class="verify">'+h(v.watch)+'</p>').join("")+
         '<small>PaperBananaBench · diagram/ref<br>实图请在授权参考库中按编号查看</small></details>':'';
     let tools=t.kits.map(key=>{
       if(!previews.has(key))previews.set(key,kitPreview(key));
       return '<button class="recipeKit" data-act="kit:'+h(key)+'" title="插入 '+h(key)+'">'+previews.get(key)+'<span>'+h(kits.find(a=>a[0]===key)[1])+'</span></button>'
     }).join("");
     return '<article class="recipe"><div><small>'+h(hints.includes(t.id)?"本图推荐 · "+t.layout:t.layout)+'</small><h3>'+h(t.name)+'</h3><p>'+h(t.action)+'</p><p class="verify">核对 · '+h(t.check)+'</p>'+extra+'</div><div class="recipeKits">'+tools+'</div></article>'
   }).join("")||note("没有匹配的画法。试试用一个动作检索，或打开组件库。");list.scrollTop=0
 }
 $("relationFilters").onclick=e=>{
   const b=e.target.closest("button");if(!b)return;
   group=b.dataset.group;
   for(const f of all("button",$("relationFilters")))f.setAttribute("aria-pressed",String(f===b));
   show()
 };
 input.oninput=show;show();input.focus();input.select()
}
