# 从可见草图到可运行 Python

本页用于转换平面参考稿或维护旧的 Python 工程。从新论文设计，或接手用户保存的 HTML，优先使用[编辑器工作流](studio.md)。

## 让构图先成立

先保存整张可见草图并打开查看。草图可以来自用户、自己的纸笔或矢量小样、允许的生成式概念稿。对机制图比对实体与方向，对架构图从输入顺着线走到输出。设计稿可有临时图符，最终标签和公式以论文为准。生成工具画错的字、误连的线和未经核实的热图在此阶段剔除。需要两版时只改变表达方式，如双路镜像与关键动作放大。不要以换色冒充构图比较。

## 由 Agent 将图拆成对象

1. 打开选定的完整 PNG/JPEG。若截图带侧栏或批注，先在本地确定真正画布的范围和缩放。按最终印刷宽度决定可读字号，测量关键水平线、共用轴和相对间距。像素只负责初始定位。
2. 先写出对象关系。稳定命名表达角色，`reference_basis` 比 `box13` 易维护。底板、文字、锚点、图标、连接线分开。网格的行列、采样索引、特征厚度与阴影是属性。箭头记录起点、终点和关系。只让照片、实测热图等真正的栅格信号保留为图像。
3. 由 Agent 在工程中写 `plan.json`，不要让用户标坐标。参考[草图](../assets/select-draft.png)与[逐对象标注](../assets/select-plan.json)。必要时放大局部测量。每个对象对应一项，数学分段和格子由组件展开。参考图只是配色示例时，不照搬它的坐标。图像不能告诉你隐藏的程序、参数或实验值，要回源取证。
4. 运行转换脚本。它核对画幅、命名和静态属性，发出逐行可读的 Python 调用并复制需要的本地库与图片。脚本不自动识别像素含义。检查生成的工程，必要时加入按数据或模型驱动的循环和自定义图元。第一次渲染若提示宽度或碰撞，直接改 Python。草图和 JSON 均不参与最终重绘，后续以工程为准，避免重生成抹掉已调细节。

```sh
# SK 已指向技能根目录。可直接运行这个小例子，再替换为自己的草图和标注。
python3 "$SK/scripts/design_to_python.py" "$SK/assets/select-plan.json" \
  --draft "$SK/assets/select-draft.png" --out demo
cd demo
python3 draw.py --out proof/v1 --pptx --dpi 216 --inspect --initial features--r2c3
python3 lib/element_check.py proof/v1.elements.json --find pool
python3 lib/element_check.py proof/v1.elements.json --pick 116,126 --pixels 780,300
```

`draw.py` 只引用本目录内的 `theme.py`、`edits.py`、`lib/` 和必要的 `assets/`。换机器检查字体与 `requirements.txt`，使用 Python 3.9+。`--out` 指新文件前缀。`.elements.json` 是渲染后的定位索引，含有效文字、局部部件、坐标、图层、来源行、字体和像素指纹，只读用于检查。`.svg` 含稳定组名和子对象 ID。PPTX 按同一组名生成，标签为原生文本。重新运行 Python 可更新关系，在 Office 中拖动不会运行 Python。

## 旧版只读定位器

需要直接拖动、编辑并导出时，用[转换命令](studio.md#已有-python-工程)。以下步骤只用于诊断旧脚本。

用浏览器打开 `proof/v1.inspect.html`，点击格子、数学分段、箭头或标签。右侧可选“部件”和“整组”，调整字号、颜色、文字、位移或参考轴，获得可放入 `adjust(f)` 的具体语句。图面来自最后一次渲染，定位页不改源文件、不实时重绘。图源有修改时，重新运行 `draw.py --inspect` 生成新版。页面内含预览与本地图元索引，不加载远程资源，分享前核对图片权限与来源注释。

已有成图可运行 `python3 lib/locator.py proof/v1.elements.json --out proof/select.html`。索引必须匹配同名 PNG 的指纹。UI 可选，Agent 可以直接查询索引并在 Python 中精修。对齐操作要选不会造成循环依赖的参考对象，编辑文字时沿用简式数学标记。

## 标注的单位和字段

| 字段 | 表达 |
|---|---|
| `title`、`canvas_px`、`width_mm` | 标题、原始草图 [宽,高]、目标印刷宽度。可选 `draft_sha256` 锁定参考版本 |
| `colors`、`sizes_pt` | 字典如 `{"feature":"#8BAAC7"}` 和 `{"body":9}`。同角色一处定义。首次转换后直接改 `theme.py` |
| `nodes` | 每项含 `id`、`kind`。普通形状用 `box:[左,上,右,下]`，或 `at:[中心x,中心y]` 搭配 `w,h`。文字和路径用 `at`。跟随对象用 `parent` 和 `offset:[dx,dy]` 代替 `at`，相对父中心。ID 用英文字母开头，可含数字、下划线和单连字符 |
| `links` | 例 `{"id":"to_fit","a":"design.e","b":"fit.w","route":"x"}`。连线端点实际在各对象锚点。不要把箭头焊在底图上 |
| 位置与几何 | 标注中的 `at,box,offset,w,h,max_w,points,via` 用草图像素。左上原点，向右向下为正。其余风格长度 `size,lw,gap,step,lift,arrow` 为印刷 pt。生成的 Python 内全部为 pt。换算系数为 `width_mm*72/(25.4*画布像素宽)` |
| 图层 | `z` 小的先画，底板建议 0，连接线默认 5，图形默认 10，文字默认 20。箭头被底板遮住时先检查层级。真实图像用 `file` 指向标注同目录下的相对路径，`source` 写来源、样本、配置与变换 |

## 在 Python 中直接画

```python
# 在 compose() 中，f 已由 Figure(宽,高,标题,COLORS,SIZES,ROOT,FONTS) 初始化。
f.add("source", "grid", 63, 42, w=25, h=32, fill="feature", rows=6, cols=4,
      selected=[2, 5], highlight="active", shadow="shade")
f.add("title", "label", 0, 24, parent="source", text="Input *X*_{i}", size=8)
f.add("pooler", "rect", 135, 42, w=55, h=28, fill="operation")
f.add("mean", "label", 0, 0, parent="pooler", text="Mean *z*_{i}", bold=True)
f.link("aggregate", "source.e", "pooler.w", route="x", gap=2)
```

- `label` 支持 `size` 角色或 pt、`bold`、`italic`、`color`、`max_w` 和 `align`（middle/start/end）。`*X*_{i}` 用真斜体和下标，`^{2}` 是上标，按字体实测宽度整体居中。`script_scale` 控制上下标比例。每行一个标签，多行共享 parent。这是简式分段，复杂矩阵、重音、嵌套和双重上下标使用专门数学后端并保留原式。
- `grid` 支持 `rows,cols,gap,layers,step,back,selected,highlight,cells`。行列从 1 起。`cells={"r2c3":"active"}` 可给单格独立角色。`rect,encoder,dot,grid` 共用 `fill,stroke,lw,shadow,lift`，默认无边框无阴影。`dot` 宽高相等。`encoder` 可 `flip=True`。特征背层的锚点按正面框计算，留出层间距。
- `path` 的 `points` 相对自身原点。`stroke,lw,dash,arrow,fill` 控制线与闭合多边形。`guard=True` 检查线穿字。`link` 用 n/s/e/w/c/ne/nw/se/sw 端点，`route="direct"`、`"x"`、`"y"` 指直连、横向折返或纵向折返。用 `hv` 或 `vh` 只转一个直角。也可 `via=[(x,y),...]` 指定绝对途经点。`arrow=0` 取消箭头。端点也可以直接引用微元素，如 `features--r2c3.e`。使用 `a_offset=(0,-2), b_offset=(0,-2)` 平移两端，`gap=(0,2)` 分配起止间距，二者用 pt。优先用动态路由，手工途经点移动后要复看。
- `image` 保存独立 PNG/JPEG，保持原始宽高比和样本来源。素材替换时更新 `file` 和 `source`，重核对数据，不要在覆盖层修饰结果。

## 按批注精修

1. 先找基准预览、对应的 Python 版本、样本和用户实际使用的导出件。注明本轮允许和必须保持的对象。旧图只有局部要改时无需重做全文和检索。
2. 在完整预览上按坐标或文字反查。裁图坐标先换回全图。`--pick` 根据外接框列出候选，折线的空白区也可能命中。核对对象名和源行。`--find` 可定位标签、格子或小公式。
3. 在 `edits.py` 的 `adjust(f)` 中写变更。下列可单独用在配套 demo。修改同一功能的全部颜色时改 `theme.py`。几何结构长期稳定后可把已验过的微调合回 `draw.py`。保留旧版。

```python
f.edit("features--r2c3", fill="#A3472B")   # 只改第 2 行第 3 格
f.edit("name--sub1", size=7.3, dy=0.25)  # 只改下标的尺寸和基线，整串会重新居中
f.move("pool", dx=4, dy=-3)              # 两个标签和两条连线会跟随
f.align("out", "result", axis="x")       # 文字中心对准图标中心
f.edit("what", text="active rows", size=8.5)
```

4. `--run1`、`--sub1`、`--sup1`、`--shadow`、`--body`、`--back1`、`--r1c1` 等在索引中可查，使用 `f.edit("组--细节", ...)` 或 `f.move`。改线头大小、线宽与走向用连线组 `f.edit("into", arrow=3, lw=.75)`。公式改变时检查各分段是否重排。整组移动时用 parent，标签单独对齐时用 align。不要把所有文字改成同一个绝对位置。
5. 再渲染并做对象与像素两次检查。以下命令针对**仅改一格**。若同时移动 pool，需要明确允许 pool、verb、what、into、outof。字号变化可能影响居中的整串，按组检查该串。不要为消除报错而放宽到全图。

```sh
python3 draw.py --out proof/v2 --pptx --dpi 216
python3 lib/element_check.py proof/v2.elements.json --against proof/v1.elements.json \
  --allow features--r2c3
python3 "$SK/scripts/scope_diff.py" proof/v1.png proof/v2.png \
  --space 260,100 --allow 33,37,43,47 --require-each
```

索引对照会拒绝越界和没有实际变化的允许项。默认不准改画布、标题或层序。`--theme 另一张.elements.json` 检查共同颜色、字号和字体角色，`--exact-theme` 也检查缺项。像素检查能发现渲染端重排。最终按实宽与放大图两次目视确认，检查母版导出后是否出现浮字、锯齿和连线遮挡。
