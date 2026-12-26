// A real four thousand-part figure. Only one repeated annotation may be synchronized.
const {chromium}=require("playwright"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const {pathToFileURL}=require("url"),os=require("os"),{execFileSync}=require("node:child_process");
const root=path.resolve(__dirname,".."),tmp=fs.mkdtempSync(path.join(os.tmpdir(),"occlusion-"));
const file=k=>path.join(tmp,k),py=(...a)=>execFileSync(process.env.PYTHON||"python3",a,{cwd:root,encoding:"utf8"});
async function test(){
 const browser=await chromium.launch({headless:true,executablePath:process.env.FIGURE_CHROME||undefined});
 try{
    py("assets/visibility.py",file("scene"));
    const errors=[],ctx=await browser.newContext({offline:true,acceptDownloads:true,viewport:{width:1440,height:940}});
    ctx.on("request",r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
    const p=await ctx.newPage();p.setDefaultTimeout(15000);p.on("pageerror",e=>errors.push(e.message));
    const open=async name=>{await p.goto(pathToFileURL(file(name)).href);await p.waitForSelector("body[data-fonts=ready]")};
    const colors=()=>p.evaluate(()=>["relief--q","profile--q","markB--body","markC--body","relief--r","profile--r","markA--body"]
          .map(k=>document.getElementById("part-"+k).getAttribute("fill").toUpperCase()));
    await open("scene/Figure.html");
    const before=await colors();
    assert.deepEqual(before.slice(0,4),Array(4).fill("#B11950"));assert.deepEqual(before.slice(4),Array(3).fill("#B94C25"));
    const target=p.locator("#part-relief--q"),b=await target.boundingBox();
    await p.mouse.dblclick(b.x+b.width/2,b.y+b.height/2);
    await p.click('[data-quick=fill][data-value="#486F95"]');
    assert.deepEqual(await colors(),["#486F95",...before.slice(1)]);
    await p.click("#editions");await p.selectOption("#storyPick","0");await p.click("#pathStrip");
    assert.equal(await p.locator(".witnessThumb[data-paired=yes]").count(),4);
    assert(await p.locator(".witnessThumb svg").count()>=5);
    assert.equal(await p.locator(".witnessThumb:first-child svg g>*").count(),1);
    await p.click("#useMarkColor");assert.deepEqual(await colors(),["#486F95",...before.slice(1)]);
    await p.click("#acceptRevision");
    const after=[...Array(4).fill("#486F95"),...before.slice(4)];
    assert.deepEqual(await colors(),after);
    await p.click("#undo");assert.deepEqual(await colors(),["#486F95",...before.slice(1)]);
    await p.click("#redo");assert.deepEqual(await colors(),after);
    await p.click("#editions");await p.click('[data-apply="1"]');
    assert.deepEqual(await colors(),after);
    assert.equal(await p.evaluate(()=>D.editions.active),1);
    for(const [id,ext] of [["save","html"],["py","py"],["svg","svg"],["pdf","pdf"]]){
        const pending=p.waitForEvent("download");await p.click("#"+id);
        await (await pending).saveAs(file("edited."+ext));
    }
    py("-I","-S",file("edited.py"),"--editor","--out",file("replay"));
    for(const ext of ["pdf","svg"])assert.ok(fs.readFileSync(file("edited."+ext)).equals(fs.readFileSync(file("replay."+ext))));
    for(const project of ["edited.html","replay.html"]){await open(project);assert.deepEqual(await colors(),after)}
    assert.deepEqual(errors,[]);
    console.log("PASS: offline terrain, four repeated markers on 3D and 2D views, no changes to the hidden ray, undo, redo, change plan, save, native exports and exact Python redraw")
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(tmp,{force:true,recursive:true}));
