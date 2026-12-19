/* Optional maintainer test. Requires local Playwright and a Chromium executable. */
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const fs=require("node:fs"), path=require("node:path"), os=require("node:os");
const {pathToFileURL}=require("node:url");
const {execFileSync}=require("node:child_process");
const root=path.resolve(__dirname,".."),scratch=fs.mkdtempSync(path.join(os.tmpdir(),"research-figure-"));
const file=s=>path.join(scratch,s);
const py=(...args)=>execFileSync(process.env.PYTHON||"python3",args,{cwd:root,encoding:"utf8"});
async function run(){
  const chrome=await chromium.launch({headless:true,executablePath:process.env.FIGURE_CHROME||undefined});
  try{
    py("assets/illustrations.py",scratch);
    py("studio/build.py",file("projection.json"),"--strict-layout","--out",file("sample.html"));
    const ctx=await chrome.newContext({offline:true,acceptDownloads:true,viewport:{width:1370,height:810}});
    const errors=[],remote=[];
    ctx.on("request",r=>{if(/^https?:/.test(r.url()))remote.push(r.url())});
    async function open(name){
      const p=await ctx.newPage();p.setDefaultTimeout(6000);
      p.on("pageerror",e=>errors.push(e.message));
      await p.goto(pathToFileURL(file(name)).href);
      await p.waitForSelector("body[data-fonts=ready]");
      return p
    }
    const p=await open("sample.html");
    async function center(name){
      const b=await p.locator("#part-"+name).boundingBox();return [b.x+b.width/2,b.y+b.height/2]
    }
    await p.mouse.dblclick(...await center("map--r7c9"));
    assert.equal(await p.evaluate(()=>part),"r7c9");
    const other=await p.getAttribute("#part-map--r7c8","fill");
    const before=await p.getAttribute("#part-map--r7c9","fill");
    await p.click('[data-quick=fill][data-value="#486F95"]');
    assert.equal(await p.getAttribute("#part-map--r7c9","fill"),"#486F95");
    assert.equal(await p.getAttribute("#part-map--r7c8","fill"),other);
    await p.click("#undo");assert.equal(await p.getAttribute("#part-map--r7c9","fill"),before);
    await p.click("#redo");
    const top=await p.evaluate(()=>geom("scan").parts.at(-1).part);
    await p.mouse.dblclick(...await center("scan--"+top));
    assert.equal(await p.evaluate(()=>part),top);
    await p.click('[data-quick=fill][data-value="#486F95"]');
    assert.equal(await p.getAttribute("#part-scan--"+top,"fill"),"#486F95");
    await p.click("#undo");
    for(const [id,ext] of [["save","html"],["py","py"],["svg","svg"],["pdf","pdf"]]){
      const pending=p.waitForEvent("download");await p.click("#"+id);
      await (await pending).saveAs(file("user."+ext));
    }
    py("-I","-S",file("user.py"),"--editor","--out",file("replay"));
    for(const ext of ["pdf","svg"])assert.ok(fs.readFileSync(file("user."+ext)).equals(fs.readFileSync(file("replay."+ext))));
    for(const name of ["user.html","replay.html"]){
      const other=await open(name);
      assert.equal(await other.getAttribute("#part-map--r7c9","fill"),"#486F95");
      await other.close()
    }
    await p.evaluate(()=>{
       transaction(()=>{D.nodes.push({id:"scriptsA",kind:"label",x:55,y:15,text:"*X*_{i}^{2} + *X*^{2}_{j}",size:10})});
       select(["scriptsA"])
    });
    await p.locator("[data-field=stack_scripts]").check();
    const x=await p.evaluate(()=>["sub1","sup1","sub2","sup2"].map(k=>geom("scriptsA").partbox[k][0]));
    assert.equal(x[0],x[1]);assert.equal(x[2],x[3]);
    const routeTest=await p.evaluate(()=>{
      const visible=["#183C47","#B42B22"];
      transaction(()=>{for(const [id,points] of [["wireAA",[[30,33],[70,63]]],["wireBB",[[30,63],[70,33]]]])
        D.nodes.push({id,kind:"path",points,arrow:3,stroke:visible.pop()})});
      openOverview();
      return flow_advice(D,activeScene)
    });
    assert.ok(routeTest.some(r=>r[0]==="cross"&&r[1]==="wireAA"&&r[2]==="wireBB"));
    const unchanged=await p.evaluate(()=>JSON.stringify(D));
    const refFile=path.join(root,"references","registered.png");
    await p.setInputFiles("#ovFile",refFile);
    await p.waitForSelector("#ovReference img");
    const widths=async()=>p.evaluate(()=>[...document.querySelectorAll("#ovViewport svg, #ovReference img")].map(n=>n.getBoundingClientRect().width));
    const sizes=await widths();
    assert.ok(sizes.length===2&&sizes[0]>405&&Math.abs(sizes[0]-sizes[1])<1);
    await p.check("#ovGray");
    assert.ok(await p.evaluate(()=>[...document.querySelectorAll("#ovViewport svg,#ovReference")].every(g=>g.style.filter==="grayscale(1)")));
    await p.click("#ovRemove");assert.equal(await p.locator("#ovReference img").count(),0);
    await p.setInputFiles("#ovFile",{name:"not-an-image.png",mimeType:"image/png",buffer:Buffer.from("<svg/>")});
    await p.waitForFunction(()=>document.getElementById("ovStatus").textContent.includes("32 MB"));
    assert.equal(await p.locator("#ovReference img").count(),0);
    await p.setInputFiles("#ovFile",refFile);
    await p.waitForSelector("#ovReference img");
    const local=await p.locator('#ovReference img').getAttribute('src');
    assert.ok(local.startsWith("blob:"));
    assert.equal(await p.evaluate(()=>JSON.stringify(D)),unchanged);
    assert.ok(!await p.evaluate(uri=>editorHTML().includes(uri),local));
    await p.click("#routeList summary");
    await p.waitForSelector("#ovRings circle");
    await p.click("#ovNone");
    await p.locator("[data-routeitem]").filter({hasText:"wireAA / wireBB"}).click();
    assert.deepEqual(await p.evaluate(()=>sel),["wireAA","wireBB"]);
    await p.waitForFunction(()=>!document.querySelector("#ovReference img"));
    await p.evaluate(()=>openOverview());
    assert.equal(await p.locator("#ovReference img").count(),0);
    await p.keyboard.press("Escape");
    const result=py("studio/handoff.py",file("user.html"),"--check",file("replay.html"));
    assert.ok(result.includes("parts.r7c9.fill"));
    // A sampled position is relative to the photo. Keep it on scale, replacement and replay.
    await p.setInputFiles("#picture",refFile);
    await p.waitForFunction(()=>chosen()?.kind==="image");
    const photo=await p.evaluate(()=>chosen().id);
    await p.click("[data-act=placeSample]");
    const marker=await p.evaluate(()=>chosen().id);
    const uv=async page=>page.evaluate(id=>{
       const m=active(id),ref=active(m.parent);
       return [50+100*m.x/ref.w,50+100*m.y/ref.h].map(n=>Math.round(n*10)/10)
    },marker);
    assert.deepEqual(await uv(p),[50,50]);
    async function enter(key,value){
      const line=p.locator("[data-field="+key+"]").first();
      await line.fill(String(value));await line.press("Enter")
    }
    await enter("sampleU",28.4);await enter("sampleV",62.5);
    assert.deepEqual(await uv(p),[28.4,62.5]);
    await p.click("#undo");assert.deepEqual(await uv(p),[28.4,50]);
    await p.click("#redo");
    await p.evaluate(id=>select([id]),photo);
    await enter("w",54);
    assert.deepEqual(await uv(p),[28.4,62.5]);
    const change=p.waitForEvent("filechooser");await p.click("[data-act=replace]");
    await (await change).setFiles(path.join(root,"assets","select-draft.png"));
    await p.waitForFunction(id=>active(id).source==="select-draft.png",photo);
    assert.deepEqual(await uv(p),[28.4,62.5]);
    for(const [id,ext] of [["save","html"],["py","py"],["pdf","pdf"],["svg","svg"]]){
      const pending=p.waitForEvent("download");await p.click("#"+id);
      await (await pending).saveAs(file("marked."+ext));
    }
    py("-I","-S",file("marked.py"),"--editor","--out",file("rerun"));
    for(const ext of ["pdf","svg"])assert.ok(fs.readFileSync(file("marked."+ext)).equals(fs.readFileSync(file("rerun."+ext))));
    for(const name of ["marked.html","rerun.html"]){
      const next=await open(name);assert.deepEqual(await uv(next),[28.4,62.5]);await next.close()
    }
    assert.deepEqual(errors,[]);assert.deepEqual(remote,[]);
    console.log("PASS: native dots, projected cells, named marks, history, save, re-open, three downloads, exact Python replay and offline operation")
  }finally{await chrome.close();fs.rmSync(scratch,{recursive:true,force:true})}
}
run().catch(e=>{console.error(e);process.exitCode=1});
