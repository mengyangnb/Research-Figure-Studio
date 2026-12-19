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
    py("studio/build.py","assets/selection.scene.json","--strict-layout","--out",file("sample.html"));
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
    await p.mouse.dblclick(...await center("pool_label--run1"));
    await p.locator("#inline").fill("Mean of\n2 rows");await p.keyboard.press("Enter");
    assert.equal(await p.textContent("#part-pool_label--run2"),"2 rows");
    await p.mouse.dblclick(...await center("input--r2c3"));
    const other=await p.getAttribute("#part-input--r2c2","fill");
    await p.click('[data-quick=fill][data-value="#486F95"]');
    assert.equal(await p.getAttribute("#part-input--r2c3","fill"),"#486F95");
    assert.equal(await p.getAttribute("#part-input--r2c2","fill"),other);
    const before=await center("pool_label--run1"),where=await center("pool--body");
    const pts=await p.getAttribute("#part-to_output--line","points");
    await p.click("#snap");
    await p.mouse.move(...where);await p.mouse.down();
    await p.mouse.move(where[0]+12,where[1],{steps:5});await p.mouse.up();
    assert.ok(Math.abs((await center("pool_label--run1"))[0]-before[0]-12)<.1);
    assert.notEqual(await p.getAttribute("#part-to_output--line","points"),pts);
    await p.click("#undo");assert.equal(await p.getAttribute("#part-to_output--line","points"),pts);
    await p.click("#redo");
    for(const [id,ext] of [["save","html"],["py","py"],["svg","svg"],["pdf","pdf"]]){
      const pending=p.waitForEvent("download");await p.click("#"+id);
      await (await pending).saveAs(file("user."+ext));
    }
    py("-I","-S",file("user.py"),"--editor","--out",file("replay"));
    for(const ext of ["pdf","svg"])assert.ok(fs.readFileSync(file("user."+ext)).equals(fs.readFileSync(file("replay."+ext))));
    for(const name of ["user.html","replay.html"]){
      const other=await open(name);
      assert.equal(await other.textContent("#part-pool_label--run2"),"2 rows");
      assert.equal(await other.getAttribute("#part-input--r2c3","fill"),"#486F95");
      await other.close()
    }
    const result=py("studio/handoff.py",file("user.html"),"--check",file("replay.html"));
    assert.ok(result.includes("parts.r2c3.fill"));
    assert.deepEqual(errors,[]);assert.deepEqual(remote,[]);
    console.log("PASS: edit, drag, anchors, history, save, re-open, three downloads, exact Python replay and offline operation")
  }finally{await chrome.close();fs.rmSync(scratch,{recursive:true,force:true})}
}
run().catch(e=>{console.error(e);process.exitCode=1});
