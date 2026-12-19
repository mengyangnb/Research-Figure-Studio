# Research Figure Studio

**把论文画成一张能继续修改的框架图。** 交给 Codex 一篇写好的论文，拿到独立 HTML。拖动模块，改一行公式，双击改一个格子，再导出 Python、SVG 和 PDF。

[下载编辑器与示例](https://github.com/mengyangnb/Research-Figure-Studio/releases/latest/download/Research-Figure-Studio-Editor.zip)　·　[只下载 Codex Skill](https://github.com/mengyangnb/Research-Figure-Studio/releases/latest/download/research-figure-studio.zip)　·　[English](docs/English.md)　·　[组件图册](skills/research-figure-studio/references/materials.png)

![在编辑器中选中均值池化模块，右侧显示选区属性，下方是自然语言输入栏](docs/editor.png)

## 第一次用，选一个入口

| 想做什么 | 打开哪个文件 | 需要什么 |
|---|---|---|
| 先试着改一张图 | 下载[编辑器包](https://github.com/mengyangnb/Research-Figure-Studio/releases/latest/download/Research-Figure-Studio-Editor.zip)，解压后打开 `离线编辑版/MeanPooling.html` | 浏览器，可离线使用 |
| 给 Codex 一篇论文，请它出图 | 安装 [research-figure-studio.zip](https://github.com/mengyangnb/Research-Figure-Studio/releases/latest/download/research-figure-studio.zip) | Codex、Python 3.9+ 和构建依赖 |
| 选中图元，用一句话改图 | 在 Mac 上打开编辑器包里的 `双击启动.command` | Python 3.9+，本机 Codex 已用 ChatGPT 账号登录 |

编辑器包已经包含 Skill 压缩包。只下载一次即可。GitHub 自动生成的 Source code 包适合阅读和开发，预制的两个示例在 [Releases](https://github.com/mengyangnb/Research-Figure-Studio/releases) 里。

## 拿自己的论文试一次

将小包解压，把里面的 `research-figure-studio` 文件夹放进 `~/.codex/skills/`。确认 `~/.codex/skills/research-figure-studio/SKILL.md` 存在。也可以把[这个目录](skills/research-figure-studio)交给 Codex 安装。已有同名的个人修改版时，先另存副本。

新开会话，附上论文和可以使用的源码或实验结果，发给 Codex 这段话。

> 用 $research-figure-studio 通读论文。先研究同领域前作怎么画方法图，再用我提供的实现核对信息流，挑一个能看出创新的具体样本，沿着它画出方法总览。没有实测数据的地方标明示意。请先给我可点击的 HTML、简短图注和图面预览，同时交付独立 Python、SVG 和 PDF。

生成时，Agent 会比较候选构图，检查箭头与公式，按印刷宽度查看标题、图元和去字后的主线。图稿中的样本、热图和定量曲线仍需作者核实。[从全文到图稿的做法](skills/research-figure-studio/SKILL.md) · [证据与数据图](skills/research-figure-studio/references/evidence.md)

## 只改一个格子

1. 打开 `MeanPooling.html`，双击左边矩阵的一个蓝色格子。检查右侧显示的行列号，修改局部填充。
2. 试着拖动中间的均值模块，观察两侧箭头，再撤销。若用本机启动器，可以选中模块后按 ⌘ K，输入“只把第一行放大 1 pt，第二行保持原样”。
3. 点**保存编辑版**，以后打开新下载的 HTML 继续修改。给合作者发 SVG，给论文排版用 PDF，需要批量重绘时用 Python。

[查看单格修改截图](docs/single-cell.png) · [查看时间对齐示例](docs/alignment.png) · [编辑手册](skills/research-figure-studio/references/studio.md) · [自然语言修改的连接方式](skills/research-figure-studio/references/connected-editor.md)

离线手改和导出不调用模型。启动器在本机发起独立的 Codex 请求，使用已有登录和账号额度，不要求额外 API Key，也不会自动继承当前对话。提交前可以检查选区文字、邻近样式和指令。HTML 与 Python 可能保留素材、图层和正文核对摘录，分享自己的工程前请检查内容与授权。

## 素材如何进入一张图

工具栏的**组件**里有 47 个深度学习绘图部件和 14 个基础组件。可以搜“局部感受野”“窗口平移”“Swin”，也可以搜页码 `52`。双击某个面、点或格子可以单独修改。右侧的**模板色卡**提供 8 组颜色。

下面的教学示例用 4 种部件构建 6 个对象。每一帧都从整数矩阵重新计算。选中中心窗口时，三行内积为 1、6、3，相加得到 10，对应输出中心和序列的第 5 个位置。

![三乘三窗口逐行扫描，在响应图和展平后的序列中同时标出对应位置](docs/window.gif)

[查看清晰的中心帧](examples/window/Figure.svg) · [运行这个例子](examples/window/README.md) · [图元检索与调用](skills/research-figure-studio/references/materials.md)

素材按几何关系整理，使用原生矢量和命名图元。原始幻灯片、原页预览和其他论文中的例图不随包分发。没有原 PPT 也能检索、插入和改色。

## 从源码生成

在本仓库根目录运行以下命令。构建需要可编辑、可嵌入的 TrueType 字体。在 Linux 上可安装 Liberation 或 DejaVu 字体。特殊字体配置见[构建手册](skills/research-figure-studio/references/studio.md)。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 examples/window/draw.py --row 2 --col 2 --out output/center
python3 -I -S output/center/Figure.py --out output/replay/Figure --editor
```

打开 `output/center/Figure.html`。首次运行会同时生成可编辑 HTML、独立 Python、SVG、PDF 和计算数据。再做一版时请使用新的输出目录。单独运行导出的 Python 只需标准库。

完整的核对方法见[验证指南](skills/research-figure-studio/references/verification.md)。随包保留 [Lucide](skills/research-figure-studio/studio/LUCIDE-LICENSE.txt) 和 [PScript](skills/research-figure-studio/studio/PSCRIPT-LICENSE.txt) 的许可说明。
