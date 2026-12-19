# 生成、改稿与验收

## 从哪个文件做

已有工程先按说明重建一份基线，核实素材、字体、输出尺寸以及手工改动。不要直接覆盖唯一原图。项目缺少生成器时再选合适的原生工具。示例命令中的 `SK` 指向当前技能根目录，`OUT` 指向项目下一个新的输出目录。在技能目录运行时可先设 `SK="$PWD"`，再切回项目。所有示例在项目中运行，避免把实验记录放进技能目录。

脚本采用 Python 3.9+。按需选已有解释器，缺包时可在隔离环境补充。只读 SVG/PPTX 结构检查使用标准库。PDF 检查用 PyMuPDF，像素对照用 Pillow。示例生成需要 ReportLab、Pillow、PyMuPDF 和可嵌入 TrueType 字体。校正示例与 NPZ 热图另需 NumPy、Matplotlib 3.6+。`--pptx` 另需 python-pptx，原生后端以 1.0.2 测试。脚本不依赖第三方绘图账号。

## GUI 交付和旧工程

新框架图优先遵循[编辑器工作流](studio.md)，直接生成可操作的 HTML。以下流程留给截图重建、维护早期 Python 工程和专用导出。

按[草图到代码](micro-editing.md)生成主工程。运行 `python3 draw.py --out proof/v1 --inspect --pptx` 导出 PDF、SVG、PNG、PPTX、元素索引与离线定位页。只需投稿图时省略 `--pptx`。字体、边界、链接、作用范围和稿件内效果按下文实测。Word 阅读另需 python-docx。渲染 SVG 请用浏览器或支持字体样式的查看器，macOS 的 sips 可能忽略斜体。检查本机依赖要实际 import 并转换一张小样。个别软件能发现包名却缺少底层动态库。

## 曲线与实验图的可运行起点

```sh
python3 "$SK/assets/calibration_figure.py" --out "$OUT/calibration" --pptx
python3 "$SK/assets/lag_figure.py" --out "$OUT/lag" --shift 6 --pptx
```

`--out` 给不带扩展名的**新前缀**。默认写 SVG、PDF 和从该 PDF 渲染的 PNG。`--pptx` 额外导出单页可编辑图。公式为可改的普通文本，曲线是可编辑自由形状，折线箭头由连接线段构成，未绑定节点。它们不提供 Office 公式或 Excel 数据表联动。若用户需要这些功能，用专用原生对象另做并验收。

- [校正示例](../assets/calibration_figure.py)用已知偏置的合成曲面解释一个标量如何从局部区域估计并作用到全图。[时间对齐示例](../assets/lag_figure.py)由信号计算相关峰，改变 `--shift` 后峰值、标注和重叠区一起更新。切勿只改图上的数。
- 准备可独立运行的源包时，把选中的示例和 [paper_scene.py](../scripts/paper_scene.py) 连同所需的 [slide_scene.py](../scripts/slide_scene.py) 按原有相对路径复制到项目，在副本上改。热图工具与这两个模块同放 `scripts/`。无需复制用户的整个仓库。
- `Scene` 用最终印刷 pt 为单位，左上角为原点，`宽度 = mm × 72 / 25.4`。`group` 创建可移动、唯一命名的同级组。`label` 用字体实测宽度，`max_w` 可锁定文本上限，`picture` 保持素材比例。`path(..., arrow=4)` 为带箭头的路径，给普通引线或辅助线设 `guard=True` 可检查其是否穿字。`check` 检查画布、文字间、文字与图片、指定线段与文字框。它不处理任意曲面、所有遮挡、真实字体墨迹或跨渲染器偏移。
- 默认按可用性找 Times New Roman、Liberation Serif 或 DejaVu Serif。`--regular 文件 --bold 文件` 可指定一对 TrueType 文件。中文需覆盖实际字符的中西文字体，必要时分字族排。缺字停止，不能以方框蒙混。SVG 和 PPTX 在其他机器重排时仍需相应字体。

## 局部修改

1. 从用户标注提取**对象、要变的属性、要保持的属性**。把截图中的真实画布定位到源画布。若完整截图画布左上为 `(L,T)`，显示宽高为 `w,h`，源宽高为 `W,H`，点映射到 `((x−L)W/w, (y−T)H/h)`。裁切图先用共同锚点求缩放和平移，核对第二个锚点。不得拿批注截图与干净导出件直接逐像素比较。
2. 锁定文字、图片、非目标模块、图例与画布中需要保持的部分。**先**从原始批注或对象边界设定允许区，留出真实描边、阴影和少量抗锯齿范围。不要从差异结果反推一个必过的大框。若只改一个共用颜色的对象，单独覆盖它。要求全图统一时才调整共用参数，检查图例是否应同步。
3. 先用同版本渲染器和字体校准干净基线，再生成新版本。核对目标确实改变，保护项没有漂移。替换素材时按清单逐张核对新旧来源，不能把预期变化也锁死。

```sh
python3 "$SK/scripts/figure_audit.py" "$NEW.svg" --native \
  --against "$OLD.svg" --lock-text --lock-images
python3 "$SK/scripts/scope_diff.py" "$OLD.png" "$NEW.png" \
  --space 1200,600 --allow 200,80,450,300 --allow 800,380,1060,480 \
  --require-each --preview-dir "$OUT/review"
```

`OLD` 和 `NEW` 是前后两版文件的路径前缀。换成任务真实的画布与矩形。`--allow` 用左、上、右、下，右下为开区间，可重复。默认 PNG 像素或 PDF 页面 pt。`--space` 可指定同宽高比的全图坐标，不含 viewBox 原点偏移。`--require-each` 检查每区有变化，重叠区仍要分别看。预览红色为范围外、青色为范围内。默认逐通道零容差，预览目录用新路径。只想检查完全一致就不传 `--allow`。遇到噪声先对齐导出链，采用非零容差时说明理由。比较渲染图不能证明底层语义未变。

## 格式验收

```sh
python3 "$SK/scripts/figure_audit.py" "$OUT/calibration.svg" --native
python3 "$SK/scripts/figure_audit.py" "$OUT/calibration.pptx" --native --connectors
python3 "$SK/scripts/figure_audit.py" "$OUT/calibration.pdf" --width-mm 180
```

两个检查脚本把报告写到标准输出，重定向到独立 JSON 即可留档。退出码 0 表示所选条件满足，1 表示核查不通过，2 表示调用或文件异常。警告需要判断，不能仅凭退出码宣称全部检查通过。

- **SVG** 查有意义的组名、真实 `text`、独立图形、嵌入图片和失效引用。抽改一处标签并实际渲染。`--native` 要求有文字和图形，无法排除大底图上只覆盖几个对象的情况。`--lock-text` 和 `--lock-images` 分别比较同格式每页的文本与图像摘要的多重集，不能证明位置、样式或对象对应关系一致。外链图片需要核实并打包。
- **PPTX** 看文字框、组、自由形状、图片及连接线分别有多少。`--live-text` 适用于保留原图的热图板，`--equations` 检查 Office 数学对象是否存在。到目标软件或可用的独立渲染器复查一页，试改文字、挪组、检查箭头和换行。未实际验证 WPS 或 PowerPoint 时，不承诺对应软件里的显示和交互。
- **PDF** 用 `--width-mm` 输入**整张独立图**放入论文后的宽度，核对字体、字号、有效位图分辨率和图幅。已排版页面用 `--page 3` 按原尺寸检查，不能再按图宽缩小整页。`--min-pt` 会连下标一起检验，应由真实需求决定。字体资源表可能含未使用的字体。可提取文字和有路径都不保证没有栅格化，需放大查看。
- **视觉复核** 按最终尺寸看是否先看见机制、能否读清最小标注，再放大看帽号、负号、字形回退、图例、连线端点、灰度可分性与透明效果。检查读者能否单靠图注还原比较条件。对孤立 SVG、PPTX 修改，不能只看另一个渲染链得到的 PNG。

### 复核可编辑文件的实际显示

检查一份副本，试改文本或移动一个命名组。确认只有目标对象发生了预期变化。查 PDF 提取文字之外，再看一次光栅化结果。曾遇到标题能正确提取中文，实际字符却是空方框，原因是渲染器没有找到相应字体。

本地有 LibreOffice 时，可用 [proof_slide.py](../scripts/proof_slide.py) 生成一份临时配置下的预览。它把完整演示文稿转成 `proof.pdf`，再将所选页渲染成 `proof.png`。只使用可信本地文件，输出目录须为新路径。示例中的 `--font-dir` 适用于有该目录的 macOS，其他系统可省略或换成本机字体目录。若需要多个目录可重复传入。只对本次进程设置字体查找路径。

```sh
python3 "$SK/scripts/proof_slide.py" "$OUT/calibration.pptx" --page 1   --out "$OUT/office-check" --font-dir /System/Library/Fonts/Supplemental
python3 "$SK/scripts/figure_audit.py" "$OUT/office-check/proof.pdf"   --page 1 --live-text --strict-glyphs
```

`--strict-glyphs` 把非空白字符映射到 0 号字形和 Unicode 替换字符列为疑点。遇到特殊编码须结合渲染判断，字体替换也可能完全没有 0 号字形。记录实际渲染器，保留嵌入字体的独立 PDF。字体文件能否随包分发需另行确定。

## 论文嵌入与复现

用户要求同步论文或已有明确约定时，核对实际引用，单独编译工作副本。检查图号、图注、浮动位置、异常换页、缺字、未定义引用和溢出。若清稿与标记稿并存，分别与各自旧版比较。仅换图且版式固定时，用实际页号和图在页面中的边界替换下例。

```sh
python3 "$SK/scripts/scope_diff.py" before.pdf after.pdf \
  --allow 3:42,51,553,279 --same-text --require-each
```

`--same-text` 比较各页提取的原始文字顺序。若本轮改了图内文字、图注或页码，按允许变化的范围单独审查正文。交付前在空目录重建一次，验证不依赖临时目录和私人绝对路径。PDF 元数据、PPTX 时间戳可能不同，分别看对象结构和渲染内容。保留上版与回退路径，说明字体、数据授权或可编辑性限制。
