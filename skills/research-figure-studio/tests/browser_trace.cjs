// Confirm reverse and forward reads of the live, printed arrows without editing the scene.
const {chromium}=require("playwright"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const {pathToFileURL}=require("url"),os=require("os"),{execFileSync}=require("node:child_process");
const root=path.resolve(__dirname,".."),tmp=fs.mkdtempSync(path.join(os.tmpdir(),"rfs-flow-"));
const file=k=>path.join(tmp,k),py=(...a)=>execFileSync(process.env.PYTHON||"python3",a,{cwd:root,encoding:"utf8"});
async function test(){
 py("studio/build.py","assets/selection.scene.json","--paper","assets/selection.example.txt","--bindings","assets/selection.checks.json",
    "--plans","assets/selection.plans.json","--strict-evidence","--out",file("Figure.html"));
 const browser=await chromium.launch({headless:true,executablePath:process.env.FIGURE_CHROME||undefined});
 try{
   const p=await browser.newPage({offline:true,viewport:{width:1460,height:980}}),errors=[];
   p.setDefaultTimeout(5500);p.on("pageerror",e=>errors.push(e.message));
   await p.goto(pathToFileURL(file('Figure.html')).href);await p.waitForSelector("body[data-fonts=ready]");
   const snapshot=()=>p.evaluate(()=>JSON.stringify([D,undo.length,redo.length,modified]));
   const before=await snapshot();
   await p.evaluate(()=>select(["output_name"]));
   await p.click('[data-act=trace]');
   const desc=()=>p.textContent("#traceSummary");
   assert.match(await desc(),/1 个对象 · 1 条箭头/);
   assert.equal(await p.innerText("#traceWhere small"),"output");
   await p.click("#traceDeep");assert.match(await desc(),/3 个关联对象 · 4 条箭头/);
   assert.equal(await p.locator("#traceDiagram svg > g:last-child rect").count(),5);
   assert.equal(await p.locator("#traceDiagram svg [id]").count(),0);
   await p.click("[data-follow='0']");await p.click("[data-follow='0']");
   assert.match(await desc(),/1 个对象 · 2 条箭头/);
   assert.equal(await p.locator("#traceWhere small").textContent(),"subset");
   assert.match(await p.textContent("#traceList"),/第 5 行 · 第 5 列/);
   const dest=process.env.RFS_SHOTS;
   if(dest)await p.screenshot({path:path.join(dest,"flow.png")});
   await p.click("#traceOut");assert.match(await desc(),/2 个关联对象 · 2 条箭头/);
   await p.click("#traceBack");
   assert.equal(await p.locator("#traceWhere small").textContent(),"pool");
   await p.click("[data-wire='0']");
   assert.deepEqual(await p.evaluate(()=>sel),["to_pool"]);
   assert.equal(await snapshot(),before);
   await p.evaluate(()=>{active("to_output").arrow=0;paint();select(["output"])});
   await p.click('[data-act=trace]');
   assert.match(await p.textContent("#traceFlags"),/缺少表示方向的箭头/);
   assert.match(await desc(),/0 个对象 · 0 条箭头/);
   assert.match(await p.textContent("#traceScope"),/1 条无箭头/);
   await p.setViewportSize({width:390,height:844});
   if(dest)await p.screenshot({path:path.join(dest,"flow-mobile.png")});
   assert(await p.evaluate(()=>{const d=$("dialog");return d.scrollWidth<=d.clientWidth+1&&d.clientWidth<390}));
   await p.click("#traceLocate");assert.deepEqual(await p.evaluate(()=>sel),["output"]);
   const graph=await p.evaluate(()=>{
     const doc=JSON.parse(JSON.stringify(D));
     doc.nodes.push({id:"cycle",kind:"link",a:"pool.n",b:"input.n"},{id:"invisible",kind:"link",a:"output.e",b:"pool.w",hidden:true});
     const g=traceGraph(doc),read=g.walk("pool","in",true);
     return [[...read.keys].sort(),[...read.wires].sort(),g.resolve("pool_label")]
   });
   assert.deepEqual(graph,[["input","pool","subset"],["cycle","row2","row5","to_pool"],"pool"]);
   assert.deepEqual(errors,[]);console.log("Connected data flow: direct, all, mapped cells, hidden edges, missing arrow, feedback loop, narrow screen and pristine history passed.");
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(tmp,{recursive:true,force:true}));
