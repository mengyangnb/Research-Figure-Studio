/* Verify the actual file:// offline experience in Chromium. No network or model. */
const {chromium}=require("playwright");
const assert=require("node:assert/strict"),fs=require("node:fs"),os=require("node:os");
const path=require("node:path"),{pathToFileURL}=require("node:url"),{execFileSync}=require("node:child_process");
const root=path.resolve(__dirname,".."),dir=fs.mkdtempSync(path.join(os.tmpdir(),"method-library-"));
const file=v=>path.join(dir,v),py=(...args)=>execFileSync(process.env.PYTHON||"python3",args,{cwd:root,encoding:"utf8"});
async function test(){
 const chrome=await chromium.launch({headless:true,executablePath:process.env.FIGURE_CHROME||undefined});
 try{
   const ctx=await chrome.newContext({offline:true,acceptDownloads:true,viewport:{width:1410,height:914}}),bad=[];
   ctx.on("request",r=>{if(/^https?:/.test(r.url()))bad.push(r.url())});
   fs.writeFileSync(file("empty.json"),JSON.stringify({width:456,height:200,nodes:[]}));
   py("studio/build.py",file("empty.json"),"--empty","--out",file("start.html"));
   const open=async(name,hash="")=>{
     const tab=await ctx.newPage();tab.setDefaultTimeout(5200);tab.on("pageerror",e=>bad.push(e.message));
     await tab.goto(pathToFileURL(file(name)).href+hash);
     await tab.waitForSelector("body[data-fonts=ready]");
     return tab
   };
   // A toolbar click leaves the button focused when the modal closes.
   // Consuming Enter must not activate it a second time.
   const direct=await open("start.html");
   await direct.click("#library");
   await direct.fill("#kitSearch","funnel");
   await direct.press("#kitSearch","Enter");
   assert.equal(await direct.locator("dialog[open]").count(),0,"Enter reopened the component picker");
   assert.deepEqual(await direct.evaluate(()=>D.nodes.map(o=>o.libraryType)),["funnel"]);
   await direct.close();
   const p=await open("start.html","#page=52");
   const count=async(n)=>assert.equal(await p.locator(".kit").count(),n);
   await count(11);
   await p.fill("#kitSearch","窗口平移");await count(1);
   await p.fill("#kitSearch","no_match_9");await count(0);
   await p.fill("#kitSearch","53");assert.match(await p.innerText("#kitResults"),/色卡/);
   await p.fill("#kitSearch","");await count(61);
   await p.click('[data-filter="局部运算"]');await count(9);
   await p.click('[data-filter=""]');
   await p.fill("#kitSearch","4x4");await count(1);
   await p.fill("#kitSearch","funnel");await count(1);
   await p.press("#kitSearch","Enter");
   const key=await p.evaluate(()=>chosen().id);
   assert.equal(await p.evaluate(()=>chosen().marks.length),15);
   const mark=id=>p.locator("#part-"+key+"--"+id);
   const old=await mark("s34front").getAttribute("fill");
   const b=await mark("s34front").boundingBox();
   await p.mouse.dblclick(b.x+b.width*.5,b.y+b.height*.5);
   assert.equal(await p.evaluate(()=>part),"s34front");
   await p.click('[data-tones=tone-fill] summary');
   await p.click('.plateTones[open] [data-value="#3A5D71"]');
   assert.equal(await mark("s34front").getAttribute("fill"),"#3A5D71");
   assert.equal(await mark("s67front").getAttribute("fill"),old);
   assert.equal(await p.locator('.plateTones[open] .tone').count(),46);
   await p.click("#undo");
   assert.equal(await mark("s34front").getAttribute("fill"),old);
   await p.click("#redo");
   await p.click('#library');await p.fill("#kitSearch","Swin");await count(1);
   await p.click('[data-act="kit:windows"]');
   assert.equal(await p.evaluate(()=>chosen().materialPages[0]),27);
   assert.deepEqual(await p.evaluate(()=>issues),[]);
   const expected=await p.evaluate(()=>D);
   for(const [id,ext] of [["save","html"],["py","py"],["pdf","pdf"],["svg","svg"]]){
     const pending=p.waitForEvent("download");await p.click("#"+id);
     await (await pending).saveAs(file("paper."+ext))
   }
   py("-I","-S",file("paper.py"),"--editor","--out",file("replay"));
   for(const ext of ["pdf","svg"])assert.ok(fs.readFileSync(file("paper."+ext)).equals(fs.readFileSync(file("replay."+ext))));
   for(const name of ["paper.html","replay.html"]){
     const tab=await open(name);
     assert.equal(await tab.getAttribute("#part-"+key+"--s34front","fill"),"#3A5D71");
     assert.deepEqual(await tab.evaluate(()=>D),expected);
     await tab.close()
   }
   await p.setViewportSize({width:390,height:768});await p.evaluate(()=>location.hash="material=network");
   await p.waitForSelector('[data-act="kit:network"]');
   assert.ok(await p.evaluate(()=>["kitResults","dialog","materialPanel"].every(id=>$(id).scrollWidth<=$(id).clientWidth+1)));
   assert.deepEqual(bad,[]);
   console.log("PASS: 61 kits, 52 and 53 lookups, category filter, group 33 face edit, original palette, undo, mobile panel, offline reload, PDF and SVG replay")
 } finally{await chrome.close();fs.rmSync(dir,{recursive:true,force:true})}
}
test().catch(e=>{console.error(e);process.exitCode=1});
