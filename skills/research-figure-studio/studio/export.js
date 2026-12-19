let imageTarget="";
function b64(bytes){
 let text="";
 for(let start=0;start<bytes.length;start+=16384)text+=String.fromCharCode(...bytes.subarray(start,start+16384));
 return btoa(text)
}
function safeData(obj){
 return JSON.stringify(obj).replaceAll("&","\\u0026").replaceAll("<","\\u003c").replaceAll(">","\\u003e")
}
function currentResources(){
 const used={};
 for(const d of D.nodes)if(d.kind==="image")used[d.file]=images[d.file];
 return {...resources,pictures:used}
}
function editorHTML(){
 return shell.replace(marker,()=>safeData({doc:D,resources:currentResources(),authorEdits:editReport()}))
}
function pyrepr(v){
 if(v===null||v===undefined)return "None";
 if(typeof v==="boolean")return v?"True":"False";
 if(typeof v==="number")return String(v);
 if(typeof v==="string")return JSON.stringify(v);
 if(Array.isArray(v))return "["+v.map(pyrepr).join(", ")+"]";
 return "{"+Object.entries(v).map(([k,t])=>pyrepr(k)+": "+pyrepr(t)).join(", ")+"}"
}
function packedString(s){
 const lines=[];
 for(let i=0;i<s.length;i+=512)lines.push("    "+JSON.stringify(s.slice(i,i+512)));
 return "(\n"+lines.join("\n")+"\n)"
}
function pythonDoc(){
 const {nodes,...info}=D;
 const lines=[
 '#!/usr/bin/env python3',
 '# -*- coding: utf-8 -*-',
 '"""可独立运行的科研框架图。使用 Python 3.9+ 标准库。',
 'python3 figure.py --out revised --editor',
 '下方是可修改的图元、色表和依赖。坐标使用印刷点，向右和向下为正。',
 '原始照片与字体子集保存在文件末尾，重绘无需其他工程文件。',
 '"""',
 '',
 'def build_figure():',
 '    return {',
 ...Object.keys(info).map(k=>"        "+pyrepr(k)+": "+pyrepr(info[k])+","),
 '        "nodes": [',
 ...nodes.map(n=>"            "+pyrepr(n)+","),
 '        ]',
 '    }',
 '',
 '',
 'def adjust(doc):',
 '    """在此维护小修改。例如修改标签字号，或移动其父对象。"""',
 '    obj = {d["id"]: d for d in doc["nodes"]}',
 ];
 let first=D.nodes.find(n=>n.kind==="label"),box=D.nodes.find(n=>n.kind==="rect");
 if(first)lines.push('    # obj['+pyrepr(first.id)+']["size"] = 10');
 if(box)lines.push('    # obj['+pyrepr(box.id)+']["x"] += 2');
 lines.push('','','# --------------------------------------------------------------',
   '# Shared renderer. You generally only need to edit the code above.',
   '# --------------------------------------------------------------',
   $("python").textContent,$("support").textContent,
   'AUTHOR_EDITS = '+pyrepr(editReport()),
   '# Embedded assets and editor template. Leave this section unchanged.',
   'RESOURCES = json.loads'+packedString(JSON.stringify(currentResources())),
   'EDITOR_TEMPLATE = '+packedString(b64(new TextEncoder().encode(shell))),
   '','if __name__ == "__main__":','    main()','');
 return lines.join("\n")
}
function toBytes(data){
 const a=new Uint8Array(data.length);
 for(let i=0;i<data.length;i++)a[i]=data.charCodeAt(i);
 return a
}
function download(payload,type,ext){
 const blob=new Blob([payload],{type}),url=URL.createObjectURL(blob);
 const file=(D.name||"Figure").replace(/[/\\?%*:|"<>]/g,"_").trim()+ext;
 const link=document.createElement("a");link.download=file;link.href=url;
 document.body.append(link);link.click();link.remove();
 setTimeout(()=>URL.revokeObjectURL(url),90000);
 toast("已请求下载 "+file)
}
function exportAction(action,force=false){
 if(comparing)return;
 try{
   if(inlineId)commitText();
   if(action==="save"){
     saveLocal();download(editorHTML(),"text/html;charset=utf-8",".html");return
   }
   const blocking=issues.filter(v=>["anchor","glyph"].includes(v.type));
   if(blocking.length){
     tab="check";showProps();toast("存在缺字或丢失的连接点。请先处理检查栏中的提示。");return
   }
   const findings=paperFindings().filter(x=>x.warning);
   if(!force&&(issues.length||findings.length)){
     const alerts=[...findings.map(x=>x.r.name+" · "+x.warning),...issues.map(x=>titleOf(active(x.id))+" · "+x.label)];
     const head=[findings.length?findings.length+" 处正文待核对":"",issues.length?issues.length+" 处排版提示":""].filter(Boolean).join("，");
     ask(head,alerts.slice(0,3).join("。")+"。可取消导出并在右侧逐项定位。","仍然导出",()=>exportAction(action,true));return
   }
   if(action==="py")download(pythonDoc(),"text/x-python;charset=utf-8",".py");
   if(action==="svg")download(as_svg(D,activeScene,fonts,images),"image/svg+xml;charset=utf-8",".svg");
   if(action==="pdf")download(toBytes(as_pdf(D,activeScene,fonts,images)),"application/pdf",".pdf");
 }catch(error){console.error(error);toast("导出失败 · "+error.message,5600)}
}
async function deflate(array){
 const bytes=await new Response(new Blob([array]).stream().pipeThrough(new CompressionStream('deflate'))).arrayBuffer();
 return b64(new Uint8Array(bytes))
}
$("picture").onchange=async e=>{
 const file=e.target.files[0],replacing=imageTarget;
 if(!file)return;
 try{
   if(!["image/png","image/jpeg"].includes(file.type)||file.size>16*1024*1024)throw new Error("请选择小于 16 MB 的 PNG 或 JPEG");
   const img=await createImageBitmap(file);const w=img.width,h=img.height;
   if(w*h>16000000)throw new Error("单张图片支持至多 1600 万像素");
   const canvas=document.createElement("canvas");canvas.width=w;canvas.height=h;
   const ctx=canvas.getContext("2d");ctx.drawImage(img,0,0);img.close();
   const rgba=ctx.getImageData(0,0,w,h).data,alpha=new Uint8Array(w*h),rgb=new Uint8Array(w*h*3);
   let hasAlpha=false;
   for(let i=0;i<w*h;i++){
      rgb[3*i]=rgba[4*i];rgb[3*i+1]=rgba[4*i+1];rgb[3*i+2]=rgba[4*i+2];
      alpha[i]=rgba[4*i+3];if(alpha[i]!==255)hasAlpha=true
   }
   const uri="data:"+file.type+";base64,"+b64(new Uint8Array(await file.arrayBuffer()));
   const path="imported/"+Date.now().toString(36)+"-"+fingerprint(uri);
   const info={w,h,rgb:await deflate(rgb),uri};if(hasAlpha)info.alpha=await deflate(alpha);images[path]=info;
   if(replacing&&active(replacing)?.kind==="image"){
     const marks=D.nodes.filter(m=>sampleOwner(m)===active(replacing));
     if(marks.some(m=>m.locked)){delete images[path];throw new Error("图片上有已锁定的取样点，请先解锁。")}
     transaction(()=>{
       const n=active(replacing),mag=Math.min(n.w/w,n.h/h);
       for(const m of marks){m.x=(m.x||0)*w*mag/n.w;m.y=(m.y||0)*h*mag/n.h}
       n.w=w*mag;n.h=h*mag;n.file=path;n.source=file.name
     });
     if(marks.length)toast("取样点按相对位置保留。替换图片后请核对实际对应区域。",4800)
   }else{
     const s=Math.min(D.width*.20/w,D.height*.28/h);
     addNode({kind:"image",id:newId("sample_"),x:D.width/2,y:D.height/2,w:w*s,h:h*s,file:path,source:file.name})
   }
 }catch(error){toast("无法插入图片 · "+error.message,5000)}
};
function openStudio(){
 try{
   let cache=JSON.parse(localStorage.getItem(storeId)||"null");
   if(cache?.doc?.nodes&&cache.doc.width>0&&cache.doc.height>0){
      D=cache.doc;Object.assign(images,cache.images||{});restored=true
   }
 }catch(e){storageError=true}
 try{drawArt()}catch(e){
   console.warn("暂存损坏，恢复到文件版",e);D=copy(original);restored=false;drawArt()
 }
 sel=[D.start||D.nodes.find(n=>n.kind==="rect"&&!n.hidden)?.id].filter(k=>active(k)&&!active(k).hidden);
 loadFaces().then(()=>{document.body.dataset.fonts="ready"});
 fit(1);paint();setTool("select");
 statusSave(restored?"已恢复暂存":storageError?"本机文件":"本机编辑");
 if(restored){undo.push(JSON.stringify(original));paperInfo();toast("已恢复上次编辑。全图样式内可恢复文件原版。",3700)}
 new ResizeObserver(()=>fit(zoomLevel)).observe(stage);
 addEventListener("pagehide",()=>{if(modified) saveLocal()});
 document.body.dataset.ready="yes";
}
openStudio();
connectStudio();
addEventListener("hashchange",openMaterialLink);
openMaterialLink();
