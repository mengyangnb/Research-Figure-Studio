# Research Figure Studio 2.0

**把论文交给 Codex，拿回一张连单个格子都能改的科研框架图。**

[下载编辑器和 7 个示例](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip) · [只下载 Codex Skill](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/research-figure-studio.zip) · [精选框架图](#gallery) · [English](docs/English.md)

![在 Research Figure Studio 2.0 中双击选中图像特征矩阵的一个格子，右侧显示可单独修改的填色](docs/editor-v2.png)

导师说“图很好，再改一个小地方”。双击上图绿色特征矩阵中的一格，换个颜色，其他格子保持原样。想改结构，也可以拖动整个模块，让绑定的箭头跟着走。

## 先试一次

| 你的目标 | 从这里开始 |
| --- | --- |
| 先看看能改到多细 | 解压[编辑器包](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip)，用浏览器打开 `离线编辑版/BalSAM.html`。离线编辑和导出不消耗模型额度。 |
| 用自己的论文出图 | 安装下方的 Skill，给 Codex 一篇论文即可。已有代码、实测图像或投稿模板时可以一起附上。 |
| 选中对象，用一句话改图 | 在 Mac 上双击包内的 `双击启动.command`。需要 Python 3.9+ 和已用 ChatGPT 账号登录的本机 Codex。 |

编辑器包已包含 Skill。GitHub 自动生成的 **Source code** 压缩包用于开发，预制的 HTML 在[发行附件](https://github.com/mengyangnb/Research-Figure-Studio/releases/tag/v2.0.0)中。

## 从论文到第一张图

### 1　安装

下载并解压 `research-figure-studio.zip`，把里面的 `research-figure-studio` 文件夹放进 `~/.codex/skills/`。确认 `~/.codex/skills/research-figure-studio/SKILL.md` 存在，再新开 Codex 会话。升级前请保留自己改过的旧版本。

也可以把下面这句话发给 Codex。

> 请从 https://github.com/mengyangnb/Research-Figure-Studio 安装 skills/research-figure-studio，检查 Python 依赖和可嵌入的字体，保留我已有的绘图工程。

### 2　附上论文，说明读者应该看懂什么

无需提前画草图或撰写图注。可以直接复制这段话。

```text
$research-figure-studio 通读这篇论文，看看同领域前作是怎样画核心机制的。
挑一个读者能跟到最后的例子，把本文与常规方法的区别画在发生变化的位置。
有源码时核对实现，明确区分示意和实测。把三种构图放在同一份 HTML 中，
打开时显示推荐稿。同时交付预览、英文图注、独立 Python、SVG 和 PDF。
```

只想快速起稿时，在末尾加一句「先给我一稿，暂不做多轮评审」。修改已有作品时，直接附上上次保存的 HTML 和修改要求。

### 3　选构图，改细节

打开生成的 `Figure.html`。从工具栏进入 **构图**，比较同一方法的三种读法。可以整稿切换，也可以只借用其中一个局部。下图用同一格贯穿输入、选行与均值计算，帮助判断哪一稿更容易读。

![三个构图并排对照，同步追踪同一列中的选中格子](docs/plan-review.png)

| 想改什么 | 怎么操作 |
| --- | --- |
| 一行文字、一个格子或一个矢量面 | 双击目标。数字挡住色块时按住 Option 或 Alt 双击，或右键选图层。 |
| 模块位置和连线 | 拖动模块。选中输出后点 **沿箭头核对**，查看直接输入、去向或展开整条路径。 |
| 全图字体、配色和尺寸 | 在 **全图样式** 中统一调整。通过 **投稿排版** 检查单栏或通栏效果。 |
| 再加一个卷积、注意力或特征结构 | 在 **组件** 里按动作搜索。内置 47 个科研图形和 14 个基础组件，可拆到局部编辑。[查看图册](skills/research-figure-studio/references/materials.png) |
| 检查正文与图是否一致 | 在 **正文** 中查看已绑定的引文、公式、代码行和连接端点。**检查** 会提示部分重叠、缺字及越界。 |

**自然语言修改**　通过启动器打开编辑器，用文件夹按钮载入自己的 HTML。选中对象，按 `⌘ K`，输入「去掉选中模块的边框，加一点浅灰阴影，保留我调过的位置」。若修改涉及手调字段，先查看差异再决定是否采用。

启动器使用本机登录发起一次独立的 Codex 请求，消耗账号额度，无需另填 API Key。它不会自动继承当前聊天。提交前请检查指令、选中对象和相关上下文，尤其是未公开的论文内容。

### 4　保存与导出

- **保存编辑版** 会下载新的 HTML。下次打开这份文件继续改图。
- **Python** 保留可修改的绘图参数和独立重绘程序。用标准库即可重绘，原始实验计算仍由实验代码负责。
- **SVG** 保留分组和文本，方便在矢量软件中精修。跨设备使用时留意字体替换。
- **PDF** 用于论文排版。导出后按实际栏宽检查小字、上下标与细线。

<a id="gallery"></a>
## 精选框架图

下面五张图根据 [PaperBananaBench](https://huggingface.co/datasets/dwzhu/PaperBananaBench) 收录的公开论文方法重绘。首张是去图去图注后的盲绘稿，后四张经过对照原论文后的修订。插图、波形及样例均为机制示意。各图均可在编辑器包的 `离线编辑版` 目录打开，点击图片可看大图。

### 树冠分割 · BalSAM

在航拍图与高程图里找到同一棵树，沿两条支路看到特征相加，再追到单棵树的掩码。[原论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/0cb66bdf0e43571eea2c3527d13fd3fd-Abstract-Conference.html) · `BalSAM.html`

[![树冠分割框架，航拍图与高程图分别编码，逐元素相加后送往解码器](docs/gallery/BalSAM.png)](docs/gallery/BalSAM.png)

### 多模态检索 · Retrv-R1

“蓝色，有两道条纹”如何定位到第二只杯子？上半图走完一次检索，下半图展开内容和关系两类词元各自的训练目标。[原论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/fac28e6ecee78ddcaa938d10bc90cf50-Abstract-Conference.html) · `Retrv-R1.html`

[![蓝色条纹杯检索，三件候选对象与各自的词元一一对应](docs/gallery/Retrv-R1.png)](docs/gallery/Retrv-R1.png)

### 陀螺仪信号恢复 · MoE-Gyro

同一段波形贯穿输入和输出。橙色标记过量程重建，蓝色标记低幅去噪，中间保留原始信号的直通路径。[原论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/ebb46358ffb50894f37b9263bbbb1d69-Abstract-Conference.html) · `MoE-Gyro.html`

[![陀螺仪双专家模型和两种处理路径的写回条件](docs/gallery/MoE-Gyro.png)](docs/gallery/MoE-Gyro.png)

### 三维语义分割 · XDiff3D

上方分出训练期的扩散特征和推理时保留的点云主干，下方展开逐层聚合与跨模态迁移。[原论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/6dd9a73945e3909810ec2c259fc27bb2-Abstract-Conference.html) · `XDiff3D.html`

[![训练阶段的扩散分支与三维语义分割主干及查询聚合详图](docs/gallery/XDiff3D.png)](docs/gallery/XDiff3D.png)

### 多源图像融合 · PRLD

两幅灯塔小图共享同一个场景，分别保留不同的亮度与细节。跟着它们看两个交替步骤怎样约束最终输出。[原论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/7921c529626c3ef26cc3308c6b73f070-Abstract-Conference.html) · `PRLD.html`

[![用灯塔场景示意图像空间、潜空间与投影约束的交替步骤](docs/gallery/PRLD.png)](docs/gallery/PRLD.png)

## 2.0 怎样设计和审图

1. **先找画法。** 从研究问题和关键动作出发，查阅相关前作。内置图谱包含 298 张参考图的分领域统计与 14 条精读笔记。可另建自己的本地图库。[图谱与构图指南](skills/research-figure-studio/references/composition.md)
2. **让创新点看得见。** 用一个输入、一次变化和对应输出讲清方法。需要空间构思时，可从授权的[视觉草案重建](skills/research-figure-studio/references/concept.md)为独立、可选中的图元。
3. **按成图判断。** 比较印刷宽度下的忠实度、创新表达、精简度、易读性和审美。可以去掉文字、切换灰度、同步对读，或安排独立审图。修订有退步时保留好稿。[审图与修订](skills/research-figure-studio/references/art-review.md)
4. **把结果交还作者。** HTML、Python 可能包含正文摘录、图层和素材。分享前检查工程内容与授权，尤其是源码绑定。公开包不含原论文图、完整参考图库、用户的原始幻灯片或评测记录。[交付检查](skills/research-figure-studio/references/revisions.md)

## 从源码运行示例

在仓库根目录执行。构建需要 Python 3.9+ 和允许嵌入的静态 TrueType 字体。具体设置见[构建手册](skills/research-figure-studio/references/studio.md)。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 skills/research-figure-studio/assets/visibility.py output/ridge
```

打开 `output/ridge/Figure.html`。下图中的相机 A 被山脊遮挡，B、C 能看到目标。点选目标后，试试同步查看剖面与观测表中的对应位置。[几何计算脚本](skills/research-figure-studio/assets/visibility.py)

![视线与地形相交的几何计算示例，三路观测中只保留两路](docs/visibility.png)

[选行与均值示例](skills/research-figure-studio/references/connected-editor.md) · [滑动窗口动画](examples/window/README.md) · [深度学习素材库](skills/research-figure-studio/references/materials.md) · [验证指南](skills/research-figure-studio/references/verification.md)

随包保留 [Lucide](skills/research-figure-studio/studio/LUCIDE-LICENSE.txt) 和 [PScript](skills/research-figure-studio/studio/PSCRIPT-LICENSE.txt) 的许可说明。
