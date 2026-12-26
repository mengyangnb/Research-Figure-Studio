// A numeric overlay and a colored cell must be independently editable at one coordinate.
const {chromium}=require("playwright"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const {pathToFileURL}=require("url"),os=require("os"),{execFileSync}=require("node:child_process");
const root=path.resolve(__dirname,".."),tmp=fs.mkdtempSync(path.join(os.tmpdir(),"rfs-layers-"));
const file=k=>path.join(tmp,k),py=(...a)=>execFileSync(process.env.PYTHON||"python3",a,{cwd:root,encoding:"utf8"});
async function test(){
 const doc=JSON.parse(fs.readFileSync(path.join(root,'assets','selection.scene.json'),'utf8'));
 doc.nodes.push({id:'over',kind:'label',parent:'input',x:0,y:-12.88,text:'7',size:8.1});
 fs.writeFileSync(file('scene.json'),JSON.stringify(doc));
 py("studio/build.py",file('scene.json'),"--out",file("Figure.html"));
 const browser=await chromium.launch({headless:true,executablePath:process.env.FIGURE_CHROME||undefined});
 try{
   const errors=[],p=await browser.newPage({offline:true,viewport:{width:1420,height:940}});
   p.setDefaultTimeout(5000);p.on("pageerror",e=>errors.push(e.message));
   await p.goto(pathToFileURL(file('Figure.html')).href);await p.waitForSelector("body[data-fonts=ready]");
   const cell=p.locator("#part-input--r2c3"),b=await cell.boundingBox(),x=b.x+b.width/2,y=b.y+b.height/2;
   const vals=()=>p.evaluate(()=>["input--r2c3","input--r2c2","input--r3c3"].map(k=>document.getElementById("part-"+k).getAttribute("fill").toUpperCase()).concat(active("over").text));
   const before=await vals();assert.notEqual(before[0],"#486F95");assert.equal(before[3],"7");
   await p.mouse.dblclick(x,y);
   assert.equal(await p.evaluate(()=>inlineId),"over");
   await p.keyboard.press("Escape");
   await p.mouse.click(x,y,{button:"right"});
   await p.waitForSelector(".hitTarget");
   const menu=p.locator('.hitTarget');assert.equal(await menu.count(),2);
   assert.match(await menu.nth(0).textContent(),/over/);assert.match(await menu.nth(1).textContent(),/第 2 行 · 第 3 列/);
   await menu.nth(1).click();
   const paint=()=>p.click('[data-quick=fill][data-value="#486F95"]');
   await paint();const after=["#486F95",...before.slice(1)];
   assert.deepEqual(await vals(),after);
   await p.click("#undo");assert.deepEqual(await vals(),before);
   await p.click("#redo");assert.deepEqual(await vals(),after);
   await p.click("#undo");
   await p.keyboard.down("Alt");await p.mouse.dblclick(x,y);await p.keyboard.up("Alt");
   assert(!await p.evaluate(()=>!!inlineId));
   await paint();assert.deepEqual(await vals(),after);
   assert.deepEqual(errors,[]);console.log("Layer targeting: text, right-click, selective color, undo/redo and Alt double click passed.");
 } finally {await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(tmp,{recursive:true,force:true}));
