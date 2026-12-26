# 视觉构思到原生图元

图像模型可以先探索形态、留白和观察尺度。科学事实来自作者提供的文本、公式、实现与获准样本。需要想象具体形态时使用本流程，例如在相同地图上解释一条边失效后的路径变化。纯粹改字、已有成熟图元、精确数据图或盲测明确不允许生成时，直接在原生工程调整。

## 选用设计草案

在已获准的生成环境中只传可公开的抽象任务。作者不用注册服务、填写密钥或另写图注。先由 Agent 写出 visual、change、keep、forbid 四个短句。用 scripts/concept.py brief 形成提示，检查没有人名、机构、稿件原句、未公开方法细节或私有路径。工具不联网。宿主具备合适的图像能力时用它做一张布局概念。若不能使用，改用原生草图照常交付。不要自动寻找外部服务。严禁向外发送受限资料。

示意性任务可以用下列内容。机器生成的边、数值和文字在核对前都不能作为事实。

```json
{"visual":"Two plan views of a river crossing and one small magnified detail.","change":"Close one bridge and indicate the new active route.","keep":"The same six vertices, positions and banks in both views.","forbid":"No city names, extra roads suggesting extra edges, measured traffic or results."}
```

## 量取、重建、脱离草案

```sh
python3 "$SK/scripts/concept.py" brief intent.json
python3 "$SK/scripts/concept.py" guide draft.png --out work/ruler.html
python3 "$SK/scripts/concept.py" rebuild draft.png measured.json --out rebuild
python3 "$SK/scripts/concept.py" guide draft.png --proof rebuild/Figure.pdf --out work/overlay.html
python3 -I -S rebuild/Figure.py --editor --out check/Redraw
```

坐标尺只在本机显示图像与像素坐标。点击位置记录角点、中心、关键端口，校样叠印可看重新排版与草案的差别。由 Agent 完成量取，不把这个步骤交还用户。图像选择是设计决定。不要对模型图逐像素描摹或复制它的偶然错误。

先独立写 verified.required 和 verified.edges。在 measured.json 提供 canvas_px、draft_sha256（由 guide 输出）、width_pt、scene 和 verified。scene 使用[原生结构](studio.md)，仅 x、y、w、h、points、via 与 align_to 偏移以草案像素计。字号、线宽、箭长、gap 和微调量仍是最终 pt。vector 的 view 与 marks 使用局部坐标。labels 必须是活字。verified.edges 是从正文核定的全部 link ID 对应的 [起点,终点]，写至局部端口如 input--r2c5，不含方位。verified.corrections 写清核对或纠正事项。可用 --plans 添加三稿；也可先重建，再用 studio/build.py 继续编辑 scene.json。

```json
{
  "canvas_px":[800,320],"draft_sha256":"replace_with_measured_digest","width_pt":320,
  "scene":{"title":"Read one row","nodes":[
    {"id":"input","kind":"grid","x":190,"y":138,"w":116,"h":120,"rows":4,"cols":4,"fill":"#6F9FBC","selected":[2],"highlight":"#CC7449"},
    {"id":"row","kind":"grid","x":589,"y":123,"w":116,"h":30,"rows":1,"cols":4,"fill":"#CC7449"},
    {"id":"edge","kind":"link","a":"input--r2c4.e","b":"row.w","gap":3},
    {"id":"name","kind":"label","x":190,"y":249,"text":"Rows"},
    {"id":"name2","kind":"label","x":589,"y":249,"text":"Selected row"}
  ]},
  "verified":{"required":["input","row"],"edges":{"edge":["input--r2c4","row"]},"corrections":["Verify one-based indexing and use the same four columns."]}
}
```

输出的 scene.json、HTML、Python、SVG 和 PDF 没有草案底图。audit.json 留在工作区。若需要真实样本，之后在 scene.json 新增有可核实来源的独立 image 对象。禁止把生成样本贴回当作实测证据。重画时通常将物体、局部细节和文字分层。用渲染后的形状核对剪裁、重复对象的身份、箭头及公式。只拷贝独立 .py 到新目录，重绘核对图面与 PDF/SVG。再打开编辑版，双击改一个微小元素，确认相邻元素保留。
