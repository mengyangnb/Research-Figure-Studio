<p align="center">
  <a href="https://mengyangnb.github.io/Research-Figure-Studio/"><img src="docs/one-small-change.png" width="100%" alt="▶ 播放宣传片「One Small Change」 · 00:29"></a><br>
  <a href="https://mengyangnb.github.io/Research-Figure-Studio/"><strong>▶ 播放宣传片「One Small Change」</strong> &nbsp;·&nbsp; 00:29</a>
</p>

<h1 align="center">Research Figure Studio</h1>

<p align="center"><strong>给 Codex 一篇论文，拿回一张连单个格子都能改的框架图。</strong></p>

<p align="center">
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/tag/v2.0.0"><img alt="Release 2.0.0" src="https://img.shields.io/badge/release-v2.0.0-12665F"></a>
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/research-figure-studio.zip"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-223343"></a>
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip"><img alt="Offline HTML editor" src="https://img.shields.io/badge/HTML-offline_editor-326D97"></a>
  <img alt="Python, SVG and PDF exports" src="https://img.shields.io/badge/export-Python_%C2%B7_SVG_%C2%B7_PDF-805C96">
</p>

<p align="center"><a href="#gallery">效果展示</a> &nbsp;·&nbsp; <a href="#quick-start">快速开始</a> &nbsp;·&nbsp; <a href="#editing">编辑教程</a> &nbsp;·&nbsp; <a href="#workflow">工作原理</a> &nbsp;·&nbsp; <a href="docs/English.md">English</a></p>

<p align="center">
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip"><b>下载编辑器与 7 个示例</b></a> &nbsp; / &nbsp;
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/research-figure-studio.zip"><b>只安装 Codex Skill</b></a>
</p>

<p align="center">
  <a href="docs/editor-v2.png"><img src="docs/editing.gif" width="100%" alt="双击一个特征格换色，拖动融合模块，箭头随之移动。撤销拖动，保留刚才的颜色。"></a><br>
  <sub>双击一个特征格换色，拖动融合模块，箭头随之移动。撤销拖动，保留刚才的颜色。</sub>
</p>

<a id="gallery"></a>

## 精选框架图

上方动图演示的是**树冠分割**。同一棵树在航拍图和高程图里各出现一次。沿着两条支路，找到它们相加的位置。 [看完整成图](docs/gallery/BalSAM.png) · [原论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/0cb66bdf0e43571eea2c3527d13fd3fd-Abstract-Conference.html) · `BalSAM.html`

点击图片查看大图。下载编辑器包，在 `离线编辑版` 目录打开同名 HTML，就能亲手修改图里的对象。

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>多模态检索 · Retrv-R1</strong><br><br>
      <a href="docs/gallery/Retrv-R1.png"><img src="docs/gallery/Retrv-R1.png" width="100%" alt="从“蓝色、两道条纹”找到第二只杯子，再看内容与关系两种词元分别学到了什么。"></a><br><br>
      从“蓝色、两道条纹”找到第二只杯子，再看内容与关系两种词元分别学到了什么。<br>
      <sub><a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/fac28e6ecee78ddcaa938d10bc90cf50-Abstract-Conference.html">原论文</a> · <code>Retrv-R1.html</code></sub>
    </td>
    <td width="50%" valign="top">
      <strong>陀螺仪信号恢复 · MoE-Gyro</strong><br><br>
      <a href="docs/gallery/MoE-Gyro.png"><img src="docs/gallery/MoE-Gyro.png" width="100%" alt="同一条波形上，橙色标出过量程重建，蓝色标出低幅去噪。"></a><br><br>
      同一条波形上，橙色标出过量程重建，蓝色标出低幅去噪。<br>
      <sub><a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/ebb46358ffb50894f37b9263bbbb1d69-Abstract-Conference.html">原论文</a> · <code>MoE-Gyro.html</code></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong>三维语义分割 · XDiff3D</strong><br><br>
      <a href="docs/gallery/XDiff3D.png"><img src="docs/gallery/XDiff3D.png" width="100%" alt="分开画训练时的扩散分支与推理时的点云主干，下方展开跨模态迁移。"></a><br><br>
      分开画训练时的扩散分支与推理时的点云主干，下方展开跨模态迁移。<br>
      <sub><a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/6dd9a73945e3909810ec2c259fc27bb2-Abstract-Conference.html">原论文</a> · <code>XDiff3D.html</code></sub>
    </td>
    <td width="50%" valign="top">
      <strong>多源图像融合 · PRLD</strong><br><br>
      <a href="docs/gallery/PRLD.png"><img src="docs/gallery/PRLD.png" width="100%" alt="两幅灯塔图共享同一场景，沿着亮度和细节看两个交替步骤怎样约束输出。"></a><br><br>
      两幅灯塔图共享同一场景，沿着亮度和细节看两个交替步骤怎样约束输出。<br>
      <sub><a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/7921c529626c3ef26cc3308c6b73f070-Abstract-Conference.html">原论文</a> · <code>PRLD.html</code></sub>
    </td>
  </tr>
</table>

五张图均根据 [PaperBananaBench](https://huggingface.co/datasets/dwzhu/PaperBananaBench) 收录的公开论文方法重绘。BalSAM 在隐藏原图及图注后完成，其余四张在对照原图后精修。图中的样本和波形用于解释机制。

<a id="quick-start"></a>

## 快速开始

### 先用浏览器试一格

[下载编辑器包](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip)，解压后打开 `离线编辑版/MeanPooling.html`。双击左侧矩阵第 2 行第 3 格，换一个颜色。点 **构图 → 同步对读**，看看这个格子被提取到了哪一行。

离线手改和导出只需浏览器。包里已附带 Skill，使用自己的论文时再安装即可。

### 用自己的论文出图

把下面这句话发给 Codex。

```text
请从 https://github.com/mengyangnb/Research-Figure-Studio 安装 skills/research-figure-studio，
检查 Python 依赖和可嵌入字体。升级时保留我已有的绘图工程。
```

<details>
<summary>手动安装与升级</summary>

下载 [Skill 压缩包](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/research-figure-studio.zip)，把里面的 `research-figure-studio` 文件夹放进 `~/.codex/skills/`。确认 `~/.codex/skills/research-figure-studio/SKILL.md` 存在。生成新图需要 Python 3.9+、[构建依赖](requirements.txt)和可嵌入的 TrueType 字体。升级前备份自定义改动。

</details>

新开 Codex 会话，附上论文 PDF 或 LaTeX 工程。有实现代码、实测样本或投稿模板时可以一起提供。无需预先写图注。

```text
$research-figure-studio 通读这篇论文，参考同领域前作的框架图。
选一个能从输入跟到输出的例子，把本文和常规方法的区别画在发生变化的位置。
有源码时核对实现，区分实测与示意。把三种构图放在同一份 HTML 中，
默认打开推荐稿，同时交付英文图注、独立 Python、SVG 和 PDF。
```

> **只想快速出一稿？** 在末尾加「先给一稿，暂不做多轮评审」。已经画过的图，直接附上最后一次保存的 HTML 和修改要求。

### 你会拿到什么

| 文件 | 用在什么时候 |
| --- | --- |
| `Figure.html` | 日常改图。点 **保存编辑版** 下载新副本，下次从这份文件继续。 |
| `Figure.py` | 用 Python 标准库重绘当前图面，或在代码里批量改参数。实验数据仍由原来的实验代码生成。 |
| `Figure.svg` | 在矢量软件中继续编辑分组和文字，跨设备时检查字体。 |
| `Figure.pdf` | 插入论文，按实际栏宽核对小字、下标和细线。 |

<a id="editing"></a>

## 编辑教程

### 换构图，保留满意的部分

同一张均值池化图，左边沿两行追踪，中间按索引展开，右边突出聚合与读出。点 **构图** 可以整稿切换，也能只借用一个区域。

![同一个格子在三个候选中的位置](docs/plan-review.png)

### 手动改图

| 想改什么 | 怎么操作 |
| --- | --- |
| 一行文字、一个格子或一个矢量面 | 双击目标。数字挡住色块时按住 Option 或 Alt 双击，或右键选图层。 |
| 模块位置和连线 | 拖动模块。选中输出后点 **沿箭头核对**，查看直接输入、去向或展开整条路径。 |
| 全图字体、配色和尺寸 | 在 **全图样式** 中统一调整。通过 **投稿排版** 检查单栏或通栏效果。 |
| 再加一个卷积、注意力或特征结构 | 在 **组件** 里按动作搜索。内置 47 个科研图形和 14 个基础组件，可拆到局部编辑。[查看图册](skills/research-figure-studio/references/materials.png) |
| 检查正文与图是否一致 | 在 **正文** 中查看已绑定的引文、公式、代码行和连接端点。**检查** 会提示部分重叠、缺字及越界。 |

### 选中对象，用一句话改

在 Mac 上双击编辑器包里的 `双击启动.command`。用文件夹按钮载入自己的 HTML，选中对象，按 `⌘ K`，输入修改要求。

```text
去掉这两个模块的边框，加一点浅灰阴影，保留我调过的位置。
```

如果指令碰到已手调的字段，先预览差异，再决定是否采用。启动器需要 Python 3.9+ 和已用 ChatGPT 账号登录的本机 Codex。它会发起独立请求，使用账号额度，无需额外 API Key。当前聊天不会自动带入，提交前请核对选区和上下文。

<a id="workflow"></a>

## 从论文到框架图

**读方法 → 找前作 → 画关键变化 → 比较构图 → 核对正文 → 交给作者编辑**

一张图能否把创新讲清楚，可以先遮住图注问一个问题。下图三台相机都朝向目标，为什么均值只用了两路观测？

![左侧地形、中间剖面、右侧观测表，相机 A 的射线被山脊遮挡](docs/visibility.png)

沿洋红色目标点看向剖面，相机 A 的视线先碰到了山脊。只有 B 和 C 看到目标，右侧的结果因此是 (9 + 5) / 2 = 7。打开 `Visibility.html` 可逐个检查这些对应位置。[查看几何计算](skills/research-figure-studio/assets/visibility.py)

1. **先找画法。** 从研究问题和关键动作出发，查阅相关前作。内置图谱包含 298 张参考图的分领域统计与 14 条精读笔记。可另建自己的本地图库。[图谱与构图指南](skills/research-figure-studio/references/composition.md)
2. **让创新点看得见。** 用一个输入、一次变化和对应输出讲清方法。需要空间构思时，可从授权的[视觉草案重建](skills/research-figure-studio/references/concept.md)为独立、可选中的图元。
3. **按成图判断。** 比较印刷宽度下的忠实度、创新表达、精简度、易读性和审美。可以去掉文字、切换灰度、同步对读，或安排独立审图。修订有退步时保留好稿。[审图与修订](skills/research-figure-studio/references/art-review.md)
4. **把结果交还作者。** HTML、Python 可能包含正文摘录、图层和素材。分享前检查工程内容与授权，尤其是源码绑定。公开包不含原论文图、完整参考图库、用户的原始幻灯片或评测记录。[交付检查](skills/research-figure-studio/references/revisions.md)

<details>
<summary><strong>从源码复现地形示例</strong></summary>

在仓库根目录执行。构建需要 Python 3.9+ 和允许嵌入的静态 TrueType 字体。具体设置见[构建手册](skills/research-figure-studio/references/studio.md)。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 skills/research-figure-studio/assets/visibility.py output/ridge
```

打开 `output/ridge/Figure.html`，下次构建请用新的输出目录。

</details>

[选行与均值示例](skills/research-figure-studio/references/connected-editor.md) · [滑动窗口动画](examples/window/README.md) · [深度学习素材库](skills/research-figure-studio/references/materials.md) · [验证指南](skills/research-figure-studio/references/verification.md)

随包保留 [Lucide](skills/research-figure-studio/studio/LUCIDE-LICENSE.txt) 和 [PScript](skills/research-figure-studio/studio/PSCRIPT-LICENSE.txt) 的许可说明。
