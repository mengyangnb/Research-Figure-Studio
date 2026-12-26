/* New design, review, evidence, style and presentation paths. No external services. */
const {chromium}=require("playwright");
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),os=require("node:os");
const {pathToFileURL}=require("node:url");
const {execFileSync}=require("node:child_process");
const root=path.resolve(__dirname,".."),scratch=fs.mkdtempSync(path.join(os.tmpdir(),"rfs-test-"));
const file=s=>path.join(scratch,s);
const py=(...args)=>execFileSync(process.env.PYTHON||"python3",args,{cwd:root,encoding:"utf8"});
async function run(){
 const chrome=await chromium.launch({headless:true,executablePath:process.env.FIGURE_CHROME||undefined});
 const errors=[],remote=[];
 try{
  const scene=JSON.parse(fs.readFileSync(path.join(root,"assets/selection.scene.json")));
  scene.nodes.find(n=>n.id==="subset_name").x=1.2;
  scene.inspection=[{fields:["fill"],ids:["input","output"]}];
  fs.writeFileSync(file("scene.json"),JSON.stringify(scene));
  py("studio/build.py",file("scene.json"),"--paper","assets/selection.example.txt","--bindings","assets/selection.implementation.json","--code-root","assets","--code-excerpts","--talk","assets/selection.talk.json","--out",file("editor.html"));
  const ctx=await chrome.newContext({offline:true,acceptDownloads:true,viewport:{width:1360,height:828}});
  ctx.on("request",r=>{if(/^https?:/.test(r.url()))remote.push(r.url())});
  async function open(name,editor=true){
    const p=await ctx.newPage();p.setDefaultTimeout(5500);
    p.on("pageerror",e=>{errors.push(e.message);console.log(e.message)});
    await p.goto(pathToFileURL(file(name)).href);
    await p.waitForSelector(editor?"body[data-fonts=ready]":"#diagram svg");return p
  }
  const p=await open("editor.html"),act=async s=>p.click(s);
  async function save(selector,name){
   const dl=p.waitForEvent("download");await act(selector);await(await dl).saveAs(file(name));return fs.readFileSync(file(name),"utf8")
  }
  const shot=async name=>{if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,name+".png")})};
  const close=async()=>act('[data-act="dismiss"]');
  await shot("editor");
  // Changing the edge of a cell is harmless. Swapping its row is not.
  assert.equal(await p.evaluate(()=>paperFindings().filter(x=>x.warning).length),0);
  assert.equal(await p.evaluate(()=>{transaction(()=>active("row2").a="input--r2c5.n");return paperFindings().filter(x=>x.warning).length}),0);
  await act("#undo");
  assert.match(await p.evaluate(()=>{transaction(()=>active("row2").a="input--r3c5.e");return paperFindings().find(x=>x.r.ids[0]==="row2").warning}),/连接位置/);
  await act("#undo");
  assert.match(await p.evaluate(()=>{transaction(()=>active("to_pool").arrow=0);return paperFindings().find(x=>x.r.inputs).warning}),/缺少直接输入/);
  await act("#undo");
  await act("#design");
  await p.fill("#relationSearch","ref_279");
  assert.equal(await p.locator("#relations .recipe").count(),4);
  await p.locator("#relations .learnArt summary").first().click();
  assert.match(await p.locator("#relations .learnArt").first().textContent(),/候选集/);
  await p.fill("#relationSearch","残差");await shot("design");
  assert.ok(await p.locator("#relations .recipe").count()>=1);
  await act('#relations [data-act="kit:residual"]');assert.ok(await p.evaluate(()=>D.nodes.length>13));
  await act("#undo");assert.equal(await p.evaluate(()=>D.nodes.length),13);
  await act("[data-tab=check]");await shot("inspect");
  assert.equal(await p.locator('[data-act^="inspect:fix"]').count(),2);
  await act('[data-act="inspect:fix:0"]');
  assert.equal(await p.getAttribute("#part-output--r1c1","fill"),await p.getAttribute("#part-input--r1c1","fill"));
  await act('[data-act="inspect:fix:0"]');
  assert.equal(await p.evaluate(()=>active("subset_name").x),0);
  await act("#undo");assert.equal(await p.evaluate(()=>active("subset_name").x),1.2);
  await act("#redo");
  await p.evaluate(()=>reveal("to_output"));
  await act('.selectionEvidence button');
  await shot("code");
  assert.equal(await p.locator(".sourcePanel pre").evaluate(x=>getComputedStyle(x).backgroundColor),"rgb(21, 45, 52)");
  assert.match(await p.textContent(".sourcePanel"),/selection_model.py/);
  async function choose(changed){
   const promise=p.waitForEvent("filechooser");await act(".sourcePanel button");
   const original=path.join(root,"assets/selection_model.py");
   await (await promise).setFiles(changed?{name:"selection_model.py",mimeType:"text/plain",buffer:Buffer.from("changed")}:original)
  }
  await choose(true);await p.waitForSelector(".sourceWarn");
  await close();await act("#undo");await act("#redo");
  await p.evaluate(()=>reveal("to_output"));await act(".selectionEvidence button");
  assert.match(await p.textContent(".sourceWarn"),/修改或移动/);
  await choose(false);await p.waitForSelector(".sourcePanel .featureLead");await close();
  await act('[data-tab="theme"]');await act('[data-act="styles"]');
  await p.fill("#styleName","Local");await p.fill("#stylePreference","Sparse panels");await act("#styleSave");
  const data=JSON.parse(await save("#styleExport","user.json"));
  assert.equal(data.type,"rfs-style-1");assert.ok(!JSON.stringify(data).includes("selection_model"));
  data.colors.feature="#114455";data.colors.unrelated="#123456";fs.writeFileSync(file("test.json"),JSON.stringify(data));
  await p.setInputFiles("#loadStyle",file("test.json"));await p.waitForSelector("#styleApply");await shot("styles");
  await act("#styleApply");
  assert.equal(await p.getAttribute("#part-input--r1c1","fill"),"#114455");
  assert.equal(await p.evaluate(()=>D.colors.unrelated),undefined);await act("#undo");
  await act("#talk");await act("#talkNext");await p.evaluate(()=>Promise.all(document.getAnimations().filter(v=>v.effect?.target?.closest("#talkCanvas")).map(a=>a.finished.catch(()=>{}))));await shot("talk");
  assert.equal(await p.locator("#talkCanvas g[data-beat='0']").first().evaluate(n=>n.style.visibility),"visible");
  await act("#talkPick");await p.locator('#talkCanvas g[data-owner="output"] rect').nth(2).click();
  assert.equal(await p.getAttribute('#talkCanvas g[data-owner="output"]',"data-beat"),"1");
  await act("#talkRevert");assert.equal(await p.getAttribute('#talkCanvas g[data-owner="output"]',"data-beat"),"3");
  await act("#talkPick");
  await p.fill("#talkNote","Public only <script>alert(1)</script>");await act("#talkKeep");
  await act("#talk");const raw=await save("#talkExport","talk.html");
  assert.ok(!raw.includes("data-owner")&&!raw.includes("selection_model")&&!raw.includes("manuscript")&&!raw.includes("只取第"));
  await close();
  const talk=await open("talk.html",false);
  await talk.keyboard.press("ArrowRight");assert.match(await talk.textContent("#body"),/Public only/);
  await talk.keyboard.press("End");assert.equal(await talk.locator("g[data-beat]").count(),13);
  assert.ok(await talk.evaluate(()=>[...document.querySelectorAll("g[data-beat]")].every(g=>g.style.visibility==="visible")));
  await talk.evaluate(()=>Promise.all(document.getAnimations().map(a=>a.finished.catch(()=>{}))));
  assert.equal(await talk.locator('g[data-beat] polyline').count(),4);
  if(process.env.SHOTS)await talk.screenshot({path:path.join(process.env.SHOTS,"show.png")});
  await save("#save","saved.html");const again=await open("saved.html");
  assert.equal(await again.evaluate(()=>D.talk[1].note),"Public only <script>alert(1)</script>");
  assert.deepEqual(await again.evaluate(()=>{
    const profile={at:0,fields:{guide:{hidden:[true,false]}}};
    return [null,{id:"guide",hidden:true},{id:"manual",hidden:true},{id:"tip"}].map(n=>talkUnavailable(n,profile))
  }),[true,false,true,false]);
  await again.click("#design");await again.setViewportSize({width:760,height:670});
  assert.ok(await again.evaluate(()=>document.getElementById("dialog").scrollWidth<=document.getElementById("dialog").clientWidth+1));
  for(const [key,ext] of [["py","py"],["pdf","pdf"],["svg","svg"]])await save("#"+key,"saved."+ext);
  py("-I","-S",file("saved.py"),"--editor","--out",file("same"));
  for(const ext of ["pdf","svg"]){
   const buf=fs.readFileSync(file("saved."+ext));assert.ok(!buf.includes("selection_model"));assert.ok(buf.equals(fs.readFileSync(file("same."+ext))))
  }
  assert.deepEqual(errors,[]);assert.deepEqual(remote,[]);
  console.log("PASS: recipe insertion, alignment and style repairs, undo, local source compare, profile, presentation, persistence, isolated redraw")
 }finally{await chrome.close();fs.rmSync(scratch,{recursive:true,force:true})}
}
run().catch(e=>{console.error(e);process.exitCode=1})
