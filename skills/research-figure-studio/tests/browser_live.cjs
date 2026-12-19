/* Optional end-to-end test for the launcher, editable components and GUI.
   Requests in this test are intercepted. It cannot spend a Codex allowance. */
const {chromium}=require("playwright");
const {spawn,execFileSync}=require("node:child_process");
const assert=require("node:assert/strict"),path=require("node:path"),fs=require("node:fs"),os=require("node:os");
const directory=path.resolve(__dirname,".."),tmp=fs.mkdtempSync(path.join(os.tmpdir(),"studio-interaction-"));
const file=v=>path.join(tmp,v),python=process.env.PYTHON||"python3";
const run=(...args)=>execFileSync(python,args,{cwd:directory,encoding:"utf8"});
let child,browser;
function getAddress(){
 return new Promise((resolve,reject)=>{
  child=spawn(python,["-S","studio/live.py",file("sample.html"),"--no-open","--idle","60"],{cwd:directory});
  let lines="";child.stdout.on("data",b=>{lines+=b;
    const match=lines.match(/http:\/\/127\.0\.0\.1:\d+\/[a-f0-9]{48}\/1/);if(match)resolve(match[0])
  });
  child.once("exit",()=>reject(Error("Local service stopped")));
  child.once("error",reject)
 })
}
async function test(){
 fs.writeFileSync(file("paper.txt"),"The selected rows are rows 2 and 5.");
 fs.writeFileSync(file("checks.json"),JSON.stringify([
   {name:"Selected positions",ids:["subset_name"],require:["Rows 2 and 5"],evidence:"rows 2 and 5"},
   {name:"Mean output",ids:["to_output"],edge:["pool","output"],directed:true,evidence:"selected rows"}
 ]));
 const rules={headings:["heading"],outputs:["output_name"],keep:["pool_label"],caption:"private initial caption",
   families:[{name:"Views",ids:["input","pool"]},{name:"Aux",ids:["subset"]}],axis:"x",singleAxis:"off"};
 fs.writeFileSync(file("meta.json"),JSON.stringify(rules));
 run("studio/build.py","--overview",file("meta.json"),"assets/selection.scene.json","--paper",file("paper.txt"),"--bindings",file("checks.json"),
     "--strict-layout","--out",file("sample.html"),"--launcher",file("test.command"));
 const url=await getAddress();
 browser=await chromium.launch({headless:true,executablePath:process.env.FIGURE_CHROME||undefined});
 const page=await browser.newPage({acceptDownloads:true,viewport:{width:1370,height:840}});
 const errs=[];
 page.on("pageerror",e=>errs.push(e.message));
 page.setDefaultTimeout(6500);
 let response,request,gate=null,onSubmit=null;
 await page.route("**/*",async route=>{
    const u=new URL(route.request().url());
    if(u.origin!==new URL(url).origin)return route.abort();
    if(u.pathname.endsWith("/status"))return route.fulfill({json:{ready:true,note:"Test fixture",projects:["demo"]}});
    if(u.pathname.endsWith("/cancel"))return route.fulfill({json:{cancelled:true}});
    if(route.request().method()==="POST"){
       assert.ok(u.pathname.endsWith("/edit"));request=route.request().postDataJSON();onSubmit?.();
       if(gate)await gate;
       return route.fulfill({json:response}).catch(()=>{})
    }
    return route.continue()
 });
 const action=k=>page.click('[data-act="'+k+'"]');
 const report=()=>page.evaluate(()=>editReport(false));
 const select=(id,part="")=>page.evaluate(([id,part])=>select(Array.isArray(id)?id:[id],part),[id,part]);
 async function submit(target,op,value){
   response={summary:"Test fixture",edits:[{target,op,value}]};
   await page.keyboard.press("Control+k");assert.equal(await page.evaluate(()=>document.activeElement.id),"aiPrompt");
   await page.fill("#aiPrompt","仅修改当前对象");await page.keyboard.press("Enter");
   if(!gate)await page.waitForFunction(()=>!running)
 }
 async function save(button,output){
   const download=page.waitForEvent("download");await page.click("#"+button);
   await (await download).saveAs(file(output))
 }
 await page.goto(url);await page.waitForSelector('body[data-fonts=ready] #aiBox.online');
 assert.equal(await page.evaluate(()=>paperFindings().length),2);
 await page.evaluate(()=>transaction(()=>active("to_output").arrow=0));
 assert.match(await page.evaluate(()=>paperFindings()[1].warning),/箭头/);await action("undo");
 await page.evaluate(()=>transaction(()=>active("heading").hidden=true));
 assert.deepEqual(await page.evaluate(()=>overviewReport().missing),["heading"]);await action("undo");
 assert.deepEqual(await page.evaluate(()=>{
    const orig=D.nodes;
    try{
      images.clip1={rgb:"abc",h:2,w:2};images.clip2={rgb:"abc",h:2,w:2};
      D.nodes=orig.concat(["clip1","clip2"].map(id=>({kind:"image",file:id,id})));
      const a=overviewReport().reused;
      images.clip2.alpha="different";
      return [a,overviewReport().reused]
    }finally{D.nodes=orig;delete images.clip1;delete images.clip2}
 }),[[["clip1","clip2"]],[]]);
 await action("publish");await action("manuscript:overview");
 assert.match(await page.innerText("#dialogBody"),/隔开 · Views/);
 await page.click("#ovKey");await page.click("#ovGray");
 assert.equal(await page.locator("#ovViewport [id]").count(),0);
 assert.equal(await page.isVisible('#ovViewport [data-node="pool_label"]'),true);
 assert.equal(await page.isVisible('#ovViewport [data-node="input_name"]'),false);
 assert.equal(await page.isVisible('#art [data-node="input_name"]'),true);
 assert.equal(await page.evaluate(()=>$("ovViewport").firstChild.style.filter),"grayscale(1)");
 await page.click("#ovNone");
 assert.equal(await page.isVisible('#ovViewport [data-node="heading"]'),false);
 await page.click("#ovAll");assert.equal(await page.isVisible('#ovViewport [data-node="heading"]'),true);
 assert.equal(await page.inputValue("#ovText"),rules.caption);
 const revised='private cross-view <sample> </textarea> "标签"';
 await page.fill("#ovText",revised);await save("ovDownload","caption.txt");
 assert.equal(fs.readFileSync(file("caption.txt"),"utf8"),revised+"\n");await page.click("#ovCommit");
 assert.deepEqual(await report(),{$document:["overview.caption"]});
 assert.equal(await page.evaluate(()=>D.overview.caption),revised);
 await save("save","caption.html");await save("py","caption.py");
 run("-I","-S",file("caption.py"),"--editor","--out",file("cap"));
 const readable=name=>JSON.parse(fs.readFileSync(file(name),"utf8").split('<script id="payload" type="application/json">')[1].split("</script>")[0]);
 for(const name of ["caption.html","cap.html"])assert.equal(readable(name).doc.overview.caption,revised);
 await action("undo");assert.deepEqual(await report(),{});
 await page.evaluate(()=>transaction(()=>D.overview.families=[{name:"Adjacent",ids:["input","subset"]},{name:"Other",ids:["pool"]}]));
 assert.deepEqual(await page.evaluate(()=>overviewReport().notes),[]);
 const groupTest=await page.evaluate(()=>{
   const old=JSON.stringify(D.overview);
   const ids=D.overview.families[0].ids;
   D.overview.families[0].ids=[...ids,'input'];
   const aligned=overviewReport().notes.slice();
   D.overview.families[1].ids=['input'];
   const cross=overviewReport().notes.slice();
   D.overview=JSON.parse(old);return [aligned,cross]
 });
 assert.deepEqual(groupTest[0],[]);assert.ok(groupTest[1].some(t=>t.includes("重合")));await action("undo");
 await page.evaluate(()=>transaction(()=>active("subset_name").text="Rows 1 and 5"));
 assert.equal(await page.innerText("#paperWarnings"),"1");
 await page.click("#pdf");assert.match(await page.innerText("#dialogTitle"),/正文/);
 await action("dismiss");await action("undo");
 await page.evaluate(()=>transaction(()=>active("to_output").a="input.e"));
 assert.equal(await page.innerText("#paperWarnings"),"1");await action("undo");
 await action("publish");await action("print:single");
 assert.equal(await page.evaluate(()=>printReading().mm),"85.0");
 assert.deepEqual(await page.evaluate(()=>issues),[]);
 assert.equal(await page.evaluate(()=>geom("input").y===geom("subset").y),true);
 assert.equal(await page.evaluate(()=>active("row2").a),"input--r2c5.e");
 await action("publish");await action("print:restore");
 assert.deepEqual(await report(),{});
 const kits=await page.evaluate(()=>kits.map(v=>v[0]));
 assert.ok(kits.includes("paired")&&kits.includes("gating"));
 for(const id of kits){
   await action("library");await action("kit:"+id);
   assert.equal(await page.evaluate(()=>chosen().libraryType),id);assert.deepEqual(await page.evaluate(()=>issues),[]);
   await action("undo");assert.deepEqual(await report(),{})
 }
 await select(["input","subset"]);await action("arrange");await action("plan:group");
 assert.equal(await page.evaluate(()=>chosen().frameGroup),true);
 await page.keyboard.press("ArrowRight");
 assert.equal(await page.evaluate(()=>geom("input_name").x===geom("input").x),true);
 await action("plan:ungroup");
 for(let i=0;i<3;i++)await action("undo");
 assert.deepEqual(await report(),{});
 await select("input","r2c3");await submit("s1","fill","#DA1B5B");
 assert.ok(!JSON.stringify(request).match(/data:image|paper\.txt|selected rows|\/Users\/|manuscript|private/));
 assert.deepEqual(await report(),{input:["parts.r2c3.fill"]});await action("diffAI");
 assert.match(await page.innerText("#dialogBody"),/#DA1B5B/);await action("dismiss");await action("undoAI");
 assert.deepEqual(await report(),{});
 await select("pool");await submit("s1","stroke","none");assert.deepEqual(await report(),{});
 await submit("s1","dx","500");assert.deepEqual(await report(),{});
 await submit("r1","fill","#112233");assert.deepEqual(await report(),{});
 let release;gate=new Promise(r=>release=r);
 const waiting=new Promise(r=>onSubmit=r);await submit("s1","fill","#78ABCE");await waiting;
 await select("output");release();await page.waitForFunction(()=>!running);
 assert.match(await page.innerText("#aiInfo"),/旧结果/);assert.deepEqual(await report(),{});
 gate=new Promise(r=>release=r);
 const submitted=new Promise(r=>onSubmit=r);await submit("s1","fill","#78ABCE");await submitted;
 await page.click("#aiCancel");release();gate=null;
 assert.deepEqual(await report(),{});
 await select("pool");await submit("s1","fill","#C8E9DF");
 assert.deepEqual(await report(),{pool:["fill"]});
 for(const [k,ext] of [["save","html"],["py","py"],["pdf","pdf"],["svg","svg"]]){
   await save(k,"after."+ext);const bytes=fs.readFileSync(file("after."+ext));
   assert.ok(!bytes.includes(url.split("/")[3]));
   if(["svg","pdf"].includes(ext))assert.ok(!bytes.includes("paper.txt")&&!bytes.includes("private initial caption"))
 }
 run("-I","-S",file("after.py"),"--editor","--out",file("rerender"));
 for(const ext of ["svg","pdf"])assert.ok(fs.readFileSync(file("after."+ext)).equals(fs.readFileSync(file("rerender."+ext))));
 await action("openProject");await page.setInputFiles("#loadDoc",file("rerender.html"));
 await page.waitForSelector("dialog[open] [data-act=confirm]");await action("confirm");
 await page.waitForFunction(()=>original.nodes.find(n=>n.id==="pool").fill==="#C8E9DF");
 assert.deepEqual(await page.evaluate(()=>issues),[]);
 assert.equal(await page.evaluate(()=>original.overview.caption),rules.caption);
 assert.deepEqual(errs,[]);console.log("PASS: no model calls. Review, caption, group order, repeated assets, directed arrows, paper, reflow, library, groups, response validation, cancellation, undo, save, reimport and exact replay.")
}
test().catch(e=>{console.error(e.stack?.replace(/[a-f0-9]{48}/g,"SESSION").slice(0,600));process.exitCode=1})
 .finally(async()=>{if(browser)await browser.close();if(child)child.kill("SIGINT");fs.rmSync(tmp,{recursive:true,force:true})})
