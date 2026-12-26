# 直接交付可编辑框架图

工具栏的“组件”提供按操作检索的[科研素材库](materials.md)。整体拖动，双击改单面、单点或单线。实物的定位点在图片属性中添加，坐标和[均匀网格索引](visual-design.md#位置对应)可以相互核对。

## 从空白起稿

先画清输入、创新动作和输出。确定箭头所表达的依赖后，再决定模块的外观。用[行选择示例](../assets/selection.scene.json)看格子、标签和索引如何关联。例图中的行号纯属教学示意。用真正的计算路径更换内容。需要重复结构或算出的几何关系时让 Python 写出同样的对象表。

```sh
# 使用已有 Python 3.9+ 环境。构建需要 Pillow、fonttools、reportlab。
python3 "$SK/studio/build.py" "$SK/assets/selection.scene.json" --out proof/example.html --proof
# 论文实际用图
python3 "$SK/studio/build.py" scene.json --name 'Figure 2' --select pool --out proof/v1.html --proof
```

`--select` 仅在对象存在时传入。`--proof` 同名输出 Python、SVG、PDF。只要编辑版时省略它。构建和独立 Python 默认提示重叠、穿字连线和越界等问题。`--strict-layout` 可让构建在有提示时停下。均使用新文件名。构建工具用随包预编译的渲染器，加载和使用 HTML 不需要联网、安装扩展或启动服务器。独立 .py 只需 Python 3.9+ 标准库。

### 场景中的关键字段

- 顶层 `width`、`height` 是印刷点。毫米乘 72 再除以 25.4。`title` 指明图意，`name` 是文件名，`colors` 为角色名到六位十六进制色的映射，`sizes` 为角色到 pt 的映射。`nodes` 从底到顶排列。稳定 `id` 用字母开头的英文、数字、单下划线或连字符，不含 `--`。图面改字时保留 ID。
- `x,y` 是中心点，原点在左上。`parent` 使其变为相对坐标。`align_to: {"x":["pool",0]}` 可单轴跟随。大面积底板可设 `locked: true` 防误拖，只有需要共同移动的对象才设为其子项。`alias` 提供图层名称。
- `rect`、`encoder`、`dot`、`grid` 用 `w,h` 控制尺寸。`fill`、`stroke`、`shadow` 使用角色名或 `#RRGGBB`，`lw` 是描边宽度，`lift` 是阴影偏移。矩阵有 `rows,cols,gap,layers,selected,highlight`。从 1 开始数，`parts: {"r2c3":{"fill":"#D67D44"}}` 单独修改一格。原矩阵选中行、遮罩若代表数值，必须与计算一致。
- `vector` 包含局部坐标系 `view` 和具名 `marks`，双击单个点、线或面调整。用[原生插图工具](visual-design.md)生成，层间保留同一索引，给局部锚点加稳定名称。
- `label` 可用 `*z*_{i}` 表示斜体和下标，`^{2}` 表示上标，`\n` 分行。`align` 取 `start/middle/end`。`size` 可用角色或 pt，`max_w` 是长度提示。`parts.sub1` 等支持 `dx,dy,size,color`。有上下标要叠排时，给标签加 `stack_scripts: true`，例如 `*X*_{i}^{2}` 会按两段宽度中较大者占位。在文字面板也可切换“上下标对齐”。手动放置的旧公式升级前先检查并去掉原先纠偏用的 `dx`。这里支持简单数学标记。对分式、多层上下标等复杂公式，拆为文字和线段并逐式核对。
- `link` 用 `a,b` 指定端点。如 `input--r2c5.e` 连到 `subset--r1c1.w`，`e/w/n/s` 表示右、左、上、下。`route` 可用 `direct,x,y,hv,vh`。`gap` 控制端点退让。`via` 为直连模式的显式折点，随端点更新时仍在绝对位置。`path` 使用 `points` 表示独立折线。表达数据依赖优先用 `link`。
- `image` 要有 `file,source,w,h`。`file` 使用项目内相对路径，保持原图宽高比。`source` 记录样本与处理来源，避免绝对路径和私人信息。单独核对图像，编辑器不验证科学含义。

## 已有 Python 工程

本技能的 `draw.py` 会输出元素索引。已有索引且相符时，省去重绘和读图反推。下列命令在工程根运行。

```sh
python3 draw.py --out proof/v1
python3 "$SK/studio/build.py" proof/v1.elements.json --root . --out proof/edit.html --proof
```

索引导入会复核图片指纹、字族和图元边界。以前的索引可能漏记单个格子的覆盖值，构建脚本会尝试恢复并比较几何，仍要用相同缩放目视对照。初次稿若由外部脚本计算数据，保留原工程。编辑器导出当前图元和真实图片，无法从一张图还原其背后模型、随机采样或数据处理程序。`*.inspect.html` 是旧工程的只读定位器。

## 作者怎样用

- 双击文字输入，按 Shift + Enter 换行。双击格子单独调整。文字遮住格子或插图时，按住 Alt（Mac 用 Option）双击选下方的格子或图元。右击重叠位置可按图层选择，矩阵会标明第几行第几列。选中格子或文字分段时，删除键只清除它的局部设置。用“文字分段”选择下标。按 Alt 单击可在嵌套模块中直接选中局部标签。单击模块后拖动，跟随文字和锚定的箭头一起更新。方向键微调，Shift 多选后对齐或分布。
- 用“复制样式”和“应用样式”匹配同类对象。整图字号、印刷宽度与共用颜色在“全图样式”里修改。单个对象的局部覆盖优先。检查栏能定位越界、缺字和部分重叠，不能判断方法或数据正确性。
- “保存编辑版”下载带有当前状态的新 HTML。下次打开或发回这一份。浏览器暂存是便利功能，清除缓存、移动文件、无痕模式或空间不足都可能影响它。下载被内置预览器限制时，用普通桌面浏览器直接打开本地文件。
- 顶部 .py、SVG、PDF 按当前画布分别导出。PDF 嵌入字体子集，文字可选。SVG 保留文本、图层 ID 和内嵌原图，在另一台机器需相应字体。使用 SVG/PDF 作为排版或投稿件。长期协作保留 HTML，或保留可以再生成它的 .py。

## 沿箭头核对

选中一个输出或带连线的对象，在右栏点“沿箭头核对”。优先查看直接输入，再展开整条路径。画面中绿色外框为当前对象，橙框是连线实际绑定的端点。点来源或去向继续追踪，点“选中连线”回到画布修改。所有缩览和亮框都留在审读窗口，不会进 PDF、Python 或 SVG。

从一张选行图练习。选输出，逆向追到均值，再追到被抽出的两行。两条连接都来自输入矩阵，起点在第 2 和第 5 行。这只是行选择的画法，连接到行首或行末只说明箭头落点，不能推断整行只剩一个标量。如果其中一行缺失，回看原文检查是不是漏画一条线。

这个工具只沿可见、具有箭头的绑定线追踪。文字会优先找到有连接的所属对象。无箭头的分叉段、普通矢量曲线、位置相邻或同色的示意物件不能当成数据依赖。看见缺口时查看“正文”里的端点、公式和缺失输入，再结合原文判断。点击定位前不改变选区，审读过程不写入撤销历史。

## 接续手改

用户发回保存的 HTML 时，优先把它当作数据读取。勿执行收到的未知脚本。保留原图，使用新目录。

```sh
python3 "$SK/studio/handoff.py" user.html --out revision
# 查看 revision/scene.json 与 authorEdits，按用户新要求改必要的字段
python3 "$SK/studio/build.py" revision/scene.json --out revised/Figure.html --proof
python3 "$SK/studio/handoff.py" user.html --check revised/Figure.html
```

`authorEdits` 记录手改过的对象与字段名，仅用于提示和比对。`--check` 会比较手改字段当前的实际值，包括原图内容和某一格。它还会检查记录中的手调字段、已保护的部件及最近的选区修改。坐标和颜色既按配置核对，也检查当前渲染位置或颜色，能识别来自父对象的移位和来自全局色表的改动。保护记录本身丢失时也会报告。作者明确要求继续移动之前调过的模块时可用 `--allow solve.x` 放行指定字段。别批量忽略差异。若移动父对象、修改共享色或换字体，依赖项可能跟随变化。字段检查无法代替视觉比对。保留锁定、作者手调位置、素材与命名。返回新版后再核实这一轮的变化范围。

作者改动独立 Python 时，用 `adjust(doc)` 或 `build_figure()` 维护对象。读完可信脚本后运行以下命令。重新生成的 HTML 可继续编辑，自动手改记录覆盖图形界面里的调整，手写 Python 变化另做对照。

```sh
python3 -I -S Figure.py --out reviewed/Figure --editor
python3 "$SK/scripts/figure_audit.py" reviewed/Figure.pdf --live-text --strict-glyphs
python3 "$SK/scripts/figure_audit.py" reviewed/Figure.svg --native
```

## 和前作同宽对读

打开“正文”里的“缩略审读与图注”，点击“同宽对照本地图”。只选择获准的非目标文献局部图、自己的初稿或用户明确解除盲测后的原图。用裁去图注及多余页边的 PNG 或 JPEG。当前图在前，对照图在后，两幅同宽。灰度切换作用于两幅图，“去掉文字”仅隐藏当前图的原生标签。点“移除对照”或关窗会清除临时对照。比较不改画布，不进入编辑指令、工程或导出。需要在工作目录保留足迹时用[同宽预览脚本](visual-design.md#看图再改)。

## 字体和验收

- 默认查找可嵌入的静态 TrueType 字族，先查 Times New Roman。字体许可、是否允许嵌入和素材权限由发布者核对。`--font-config config.json` 可指定 `{"families":{"My Serif":["regular.ttf","bold.ttf","italic.ttf","bolditalic.ttf"]},"chinese":"cjk.ttf"}`。路径相对调用目录。需有真实支持目标字的可嵌入字体。字库按文档和常用字符裁剪，生僻字可能需要补足字库后重建。更换字族必须重看排版。
- 检查页面、PDF 与 SVG 是否同一版本。至少验证一次拖动父级、修改标签或单格后保存重开，导出 .py 并重绘。子集字体支持范围、原图处理、箭头重排和版面检查提示要按图核对。检查输入来源，避免对外分享未授权的样本或工程注释。
- 维护渲染器才需要 PScript 0.8.1。仅修改 `studio/drawing.py` 后运行 `python3 studio/compile_core.py` 同步 JavaScript。`build.py` 检查源码摘要。浏览器和独立脚本使用同一套坐标、字体测量与矢量输出逻辑。
