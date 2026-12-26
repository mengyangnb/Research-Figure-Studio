// Exercise the same edit path with deterministic replies. No calls to any language model.
const {chromium}=require("playwright"),fs=require("node:fs"),path=require("node:path");
const assert=require('node:assert/strict'),{pathToFileURL}=require("url"),os=require("node:os"),{execFileSync}=require("node:child_process");
const root=path.resolve(__dirname,".."),work=fs.mkdtempSync(path.join(os.tmpdir(),"review-editor-"));
const file=s=>path.join(work,s),py=(...args)=>execFileSync(process.env.PYTHON||"python3",args,{cwd:root,encoding:"utf8"});
let browser;
async function test(){
 py("studio/build.py","assets/selection.scene.json","--plans","assets/selection.plans.json","--proof","--out",file("Studio.html"));
 browser=await chromium.launch({headless:true,executablePath:process.env.FIGURE_CHROME||undefined});
 const page=await browser.newPage({viewport:{width:1380,height:890}}),errors=[];
 page.setDefaultTimeout(5000);page.on("pageerror",e=>errors.push(e.message));
 await page.route(/^https?:/,r=>r.abort());
 const open=async f=>{await page.goto(pathToFileURL(file(f)).href);await page.waitForSelector("body[data-fonts=ready]")};
 const view=async()=>page.evaluate(()=>({doc:D,issues,dialog:$("dialog").open}));
 const edit=(key,sub,op,value)=>page.evaluate(([key,sub,op,value])=>{
    select([key],sub);$("aiPrompt").value="fixture-private-phrase";
    const ctx=selectionContext();applyCodex(ctx,{summary:"fixture",edits:[{target:"s1",op,value}]});
    return ctx.request.items[0]
 },[key,sub,op,value]);
 const at=(doc,id)=>doc.nodes.find(n=>n.id===id);
 const readColor=async()=>at((await view()).doc,"input").parts?.r2c3?.fill;
 await open("Studio.html");
 // A local lens must operate at fixed print size, on existing as well as three-plan projects.
 const zoomSubject=async()=>{
   await page.evaluate(()=>select(["input"]));
   const base=(await view()).doc;
   const request=()=>page.click('[data-act="lens:110"]');
   await request();assert((await view()).dialog);
   const revisionBoxes=()=>page.locator(".revisionPair svg").evaluateAll(items=>items.map(n=>n.getAttribute("viewBox")));
   const close=await revisionBoxes();assert.equal(close.length,2);assert.equal(close[0],close[1]);
   await page.click("#revisionScope");const wide=await revisionBoxes();
   assert.deepEqual(wide,Array(2).fill([0,0,base.width,base.height].join(" ")));assert.notDeepEqual(wide,close);
   await page.click("#revisionScope");assert.deepEqual(await revisionBoxes(),close);
   assert.deepEqual((await view()).doc,base);
   await page.keyboard.press("Escape");assert.deepEqual((await view()).doc,base);
   await request();await page.click("#acceptRevision");
   const next=(await view()).doc;
   assert(Math.abs(at(next,"input").w/at(base,"input").w-1.1)<.0001);
   assert(Math.abs(at(next,"input_name").y/at(base,"input_name").y-1.1)<.0001);
   assert.equal(at(next,"input_name").size,at(base,"input_name").size);
   assert.equal(at(next,"row2").a,at(base,"row2").a);
   assert.deepEqual(at(next,"input").lift,at(base,"input").lift);
   assert.deepEqual(at(next,"subset"),at(base,"subset"));
   assert.match(next.journal.rounds[0].reason,/110%/);
   await page.click("#undo");assert.deepEqual((await view()).doc,base)
 };
 await zoomSubject();
 const repaired=await page.evaluate(()=>{
    const prior=JSON.stringify(D);
    const e=active("row2");const ab=[e.a,e.b];
    transaction(()=>{e.a=ab[0].split('.')[0]+'.w';e.b=ab[1].split('.')[0]+'.e'});
    const tips=adviceList(true),idx=tips.findIndex(t=>t.id==="row2"&&t.kind==="inward");
    if(idx<0)throw Error("missed inverted source and target");
    inspectorAction("inspect:fix:"+idx);
    const link=active("row2");
    return [ab,[link.a,link.b],JSON.stringify(D)===prior]
 });
 assert.deepEqual(repaired[0],repaired[1]);assert(repaired[2]);
 await page.click('#undo');assert.notDeepEqual([at((await view()).doc,'row2').a,at((await view()).doc,'row2').b],repaired[0]);
 await page.click('#undo');
 const baseline=JSON.stringify((await view()).doc);
 // Move the pool close enough to its output that the connector no longer fits.
 const initial=JSON.parse(baseline);
 const a0=at(initial,"pool"),b0=at(initial,"output"),vertical=Math.abs(a0.x-b0.x)<.05;
 const clearance=2*at(initial,"to_output").gap+1;
 const delta=(vertical?b0.y-a0.y-(a0.h+b0.h)/2:b0.x-a0.x-(a0.w+b0.w)/2)-clearance;
 assert(delta>0);
 await edit("pool","",vertical?"dy":"dx",String(delta));
 assert.equal((await view()).dialog,true);
 assert.equal(JSON.stringify((await view()).doc),baseline);
 assert.match(await page.textContent("#dialog"),/连接过短|经过其他对象|相碰/);
 await page.keyboard.press("Escape");
 assert.equal(JSON.stringify((await view()).doc),baseline);
 await page.click("#editions");assert.equal(await page.locator(".edSample svg").count(),3);
 assert.equal(await page.locator(".edSample svg [id]").count(),0);
 const snapshot=JSON.stringify((await view()).doc);
 await page.click("#pressCheck");await page.waitForSelector(".inkReadings>div");
 assert.equal(await page.locator(".inkReadings>div").count(),3);
 assert.match(await page.textContent('.inkLedger'),/文字相关深色笔画/);
 const sanity=await page.evaluate(()=>{
    const v=new Uint32Array(100);v.fill(70);v.fill(0,15,25);v.fill(0,60,88);
    return inkBreaks(v,100,100).map(z=>z.pt)
 });
 assert.deepEqual(sanity,[28,10]);
 await page.click("#testStart");
 assert.equal(await page.locator(".inkMark").count(),0);
 assert.equal(await page.locator(".inkLedger:visible").count(),0);
 assert.match(await page.textContent('#questionText'),/第 3 行/);
 assert.equal(await page.locator(".edSample .storyOverlay").count(),0);
 assert.equal(await page.textContent("#testAnswer"),"");
 assert.equal(await page.locator(".edChoice .edTop:visible").count(),0);
 await page.click("#testReveal");
 assert.match(await page.textContent("#testAnswer"),/不会/);
 assert.doesNotMatch(await page.textContent("#testAnswer"),/依据已改动/);
 assert.equal(await page.locator(".edSample .storyOverlay").count(),24);
 await page.click("#testMore");
 assert.equal(await page.textContent("#testAnswer"),"");
 assert.equal(await page.locator(".edSample .storyOverlay").count(),0);
 await page.click("#testReveal");assert.match(await page.textContent("#testAnswer"),/增加 1/);
 assert.equal(await page.locator(".edSample .storyOverlay").count(),18);
 const changed=await page.evaluate(()=>{
    const local=structuredClone(D),t=local.editions.reading[1].test;
    local.nodes.find(n=>n.id==="pool_label").text="Max";
    return evidenceChanged(t,local,render_model(local,fonts))
 });
 assert.equal(changed,true);
 await page.click("#testStart");
 assert.equal(await page.locator(".edChoice .edTop:visible").count(),3);
 assert.equal(await page.locator(".edSample .storyOverlay").count(),0);
 assert.equal(JSON.stringify((await view()).doc),snapshot);
 await page.selectOption("#storyPick","0");assert.equal(await page.locator(".edSample .storyOverlay").count(),6);
 assert.match(await page.textContent('#storyID'),/input--r2c3/);
 await page.click("#pathStrip");
 assert.equal(await page.locator('.witnessThumb').count(),4);
 assert.equal(await page.locator('.witnessThumb svg [id]').count(),0);
 assert.equal(await page.locator('.witnessThumb[data-paired]').count(),2);
 assert.equal(await page.locator('#useMarkColor').count(),0);
 await page.click('[data-path-index="1"]');assert.match(await page.textContent('#storyID'),/subset--r1c3/);
 await page.click("#testStart");assert.equal(await page.locator('.witnessStrip').isVisible(),false);
 await page.click("#testStart");assert.equal(await page.locator('.witnessStrip').isVisible(),true);
 await page.click("#storyNext");await page.click("#storyNext");assert.match(await page.textContent('#storyID'),/output--r1c3/);
 await page.click("#storyPrev");assert.match(await page.textContent('#storyID'),/pool/);
 await page.selectOption("#storyPick","1");assert.match(await page.textContent('#storyID'),/input--r5c3/);
 await page.check("#storyZoom");
 const spans=await page.locator(".edSample svg").evaluateAll(list=>list.map(el=>el.viewBox.baseVal.width));
 assert.equal(new Set(spans).size,1);assert(spans[0]<210);
 await page.check("#storyMute");await page.check("#storyGray");
 assert(await page.locator(".edSample text").count()>0);
 assert(await page.locator(".edSample text").evaluateAll(a=>a.every(e=>e.style.visibility==="hidden")));
 assert(await page.locator(".edSample svg").evaluateAll(a=>a.every(e=>e.style.filter.includes("grayscale"))));
 await page.selectOption("#storyPick","");assert.equal(await page.locator(".storyOverlay").count(),0);
 assert.equal(JSON.stringify((await view()).doc),snapshot);
 await page.selectOption("#atlasSelect","science_applications");assert.match(await page.textContent("#atlasReading"),/50 张/);
 await page.click('[data-detail="0"]');await page.click("#edSet");assert.equal((await view()).doc.editions.active,0);
 await page.click('#editions');await page.click('[data-apply="1"]');assert.equal((await view()).doc.editions.active,1);
 await page.click('#undo');assert.equal((await view()).doc.editions.active,0);
 await page.click('#editions');await page.selectOption("#edScope","operation");await page.click('[data-take="2"]');
 await page.click('#acceptRevision');assert.equal(at((await view()).doc,"pool").w,70);
 assert.equal((await view()).doc.editions.active,0);await page.click('#undo');
 await edit("input","r2c3","fill","#CA2859");assert.equal(await readColor(),undefined);
 assert.match(await page.textContent('#dialog'),/同一标记填色不同/);
 await page.click('#acceptRevision');assert.equal(await readColor(),"#CA2859");
 const solo=(await view()).doc;
 await page.click('#editions');await page.selectOption("#storyPick","0");await page.click("#pathStrip");
 await page.click('[data-path-index="3"]');assert.equal(await page.locator('#useMarkColor').count(),0);
 await page.click('[data-path-index="1"]');await page.click('#useMarkColor');
 assert.match(await page.textContent('#dialog'),/已确认设置/);
 await page.keyboard.press("Escape");
 assert.deepEqual((await view()).doc,solo);
 await page.click('#editions');await page.selectOption("#storyPick","0");await page.click("#pathStrip");
 await page.click('#useMarkColor');assert.deepEqual((await view()).doc,solo);
 await page.click('#acceptRevision');
 const paired=(await view()).doc;
 assert.equal(at(paired,"subset").parts.r1c3.fill,"#CA2859");
 assert.deepEqual(paired.nodes.filter(n=>n.id!=="subset"),solo.nodes.filter(n=>n.id!=="subset"));
 assert.deepEqual(Object.keys(at(paired,"subset").parts),["r1c3"]);
 assert.deepEqual(await page.evaluate(()=>checkReading(D,activeScene)),[]);
 await page.click('#undo');assert.deepEqual((await view()).doc,solo);
 assert.match(await page.evaluate(()=>{const t=active("subset");const prior=t.locked;t.locked=true;
    try{paintWitness(D.editions.reading[0],"input--r2c3");return ""}catch(e){return e.message}
    finally{if(prior===undefined)delete t.locked;else t.locked=prior}
 }),/锁定/);
 assert.deepEqual((await view()).doc,solo);
 await edit("pool_label","","sizeDelta","0.5");assert.equal(await readColor(),"#CA2859");
 let item=await edit("input","r2c3","fill","#20AA85");
 assert.deepEqual(item.preserve,["fill"]);assert.equal(await readColor(),"#CA2859");
 await page.locator("dialog #dialogBody [data-act=dismiss]").click();
 await edit("input","r2c3","fill","#20AA85");await page.click("#acceptRevision");
 assert.equal(await readColor(),"#20AA85");await page.click("#undo");assert.equal(await readColor(),"#CA2859");
 await page.evaluate(()=>transaction(()=>active("pool").x+=1));
 await page.click("#editions");await page.click('[data-apply="2"]');
 await page.waitForSelector('#acceptRevision');assert.equal((await view()).doc.editions.active,0);
 await page.click("#acceptRevision");assert.equal((await view()).doc.editions.active,2);assert.equal(await readColor(),"#CA2859");
 await page.evaluate(()=>select(["input"],"r1c2"));await page.click("#journal");await page.click("#pinChoice");
 await page.keyboard.press("Escape");await edit("input","r1c2","fill","#987654");
 assert.equal((await view()).dialog,true);await page.keyboard.press("Escape");
 await page.evaluate(()=>{select(["pool"]);transaction(()=>active("pool").fill="#6789AB")});
 await edit("pool","","fill","#987654");assert.equal((await view()).dialog,true);await page.keyboard.press("Escape");
 await page.evaluate(()=>select(["input"],"r1c2"));
 await page.click("#editions");await page.check("#storyZoom");
 assert.match(await page.textContent("#storyID"),/input--r1c2/);await page.keyboard.press("Escape");
 const exportBody=await page.evaluate(()=>[editorHTML(),pythonDoc()]);
 assert(!exportBody.some(x=>x.includes("fixture-private-phrase")));
 fs.writeFileSync(file("Copy.html"),exportBody[0]);fs.writeFileSync(file("Copy.py"),exportBody[1]);
 py("-I","-S",file("Copy.py"),"--editor","--out",file("Again"));
 for(const f of ["Copy.html","Again.html"]){
   await open(f);assert.equal(await readColor(),"#CA2859");
   assert.equal((await view()).doc.editions.active,2);
   await edit("input","r2c3","fill","#82CF45");assert.equal(await readColor(),"#CA2859");
   await page.waitForSelector("#acceptRevision");await page.keyboard.press("Escape");
   await page.click("#journal");await page.check("#alwaysCheck");await page.keyboard.press("Escape");
   await edit("subset","","fill","#449922");await page.click("#acceptRevision");assert.equal(at((await view()).doc,"subset").fill,"#449922")
 }
 py("studio/build.py","assets/selection.scene.json","--out",file("Single.html"));
 await open("Single.html");assert(!(await view()).doc.editions);
 await zoomSubject();
 assert.deepEqual(errors,[]);console.log("PASS. Print-size lens, three visual layouts, single-zone transplant, multi-round conflict, single-cell pins, manual move, undo, HTML and Python persistence. No model calls.")
}
test().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{if(browser)await browser.close();fs.rmSync(work,{recursive:true,force:true})})
