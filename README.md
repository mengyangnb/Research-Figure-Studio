<p align="center">
  <a href="https://mengyangnb.github.io/Research-Figure-Studio/"><img src="docs/one-small-change.png" width="100%" alt="▶ 播放宣传片「One Small Change」 · 00:29"></a><br>
  <a href="https://mengyangnb.github.io/Research-Figure-Studio/"><strong>▶ 播放宣传片「One Small Change」</strong> &nbsp;·&nbsp; 00:29</a>
</p>

<h1 align="center">Research Figure Studio</h1>

<p align="center"><strong>给助手一篇论文，拿回一张连单个格子都能改的框架图。</strong></p>

<p align="center">Windows · macOS · Linux &nbsp; / &nbsp; Codex · Claude Code · WorkBuddy · Cursor · Gemini CLI · Copilot · OpenCode</p>

<p align="center">
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/tag/v2.1.0"><img alt="Release 2.1.0" src="https://img.shields.io/badge/release-v2.1.0-12665F"></a>
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/research-figure-studio.zip"><img alt="Agent Skill" src="https://img.shields.io/badge/Agent-Skill-223343"></a>
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/Research-Figure-Studio-Editor.zip"><img alt="Offline HTML editor" src="https://img.shields.io/badge/HTML-offline_editor-326D97"></a>
  <img alt="Python, SVG and PDF exports" src="https://img.shields.io/badge/export-Python_%C2%B7_SVG_%C2%B7_PDF-805C96">
</p>

<p align="center"><a href="#gallery">效果展示</a> &nbsp;·&nbsp; <a href="#quick-start">快速开始</a> &nbsp;·&nbsp; <a href="#editing">编辑教程</a> &nbsp;·&nbsp; <a href="#workflow">工作原理</a> &nbsp;·&nbsp; <a href="docs/English.md">English</a></p>

<p align="center">
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/Research-Figure-Studio-Editor.zip"><b>下载编辑器与 7 个示例</b></a> &nbsp; / &nbsp;
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/research-figure-studio.zip"><b>下载通用 Skill</b></a>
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

[下载编辑器包](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/Research-Figure-Studio-Editor.zip)，解压后打开 `离线编辑版/MeanPooling.html`。双击左侧矩阵第 2 行第 3 格，换一个颜色。点 **构图 → 同步对读**，看看这个格子被提取到了哪一行。

离线手改和导出只需浏览器。包里已附带 Skill，使用自己的论文时再安装即可。

### 用自己的论文出图

下载 [通用 Skill](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/research-figure-studio.zip)。如果已经下载编辑器包，里面有同一份 ZIP。

| 你用的工具 | 怎么安装 | 新会话里怎么调用 |
| --- | --- | --- |
| [WorkBuddy](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | 在 **技能 → 添加技能 → 上传技能** 选择小包 `research-figure-studio.zip` | 附上论文，输入「用 research-figure-studio 画一张可编辑框架图」 |
| [Claude Code](https://code.claude.com/docs/en/skills) | 解压小包，运行安装器，选 **1** | `/research-figure-studio` 后面加要求 |
| [Codex](https://developers.openai.com/codex/skills/) | 运行安装器，选 **3** | `$research-figure-studio` 后面加要求 |
| [Cursor](https://cursor.com/docs/context/skills) · [Gemini CLI](https://geminicli.com/docs/cli/skills/) · [Copilot](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) · [OpenCode](https://opencode.ai/docs/skills/) | 运行安装器，依次对应 **4、5、6、7** | 在支持 Skills 的版本中选用该技能，或直接说出技能名 |

**Windows** 解压后进入含 `SKILL.md` 的文件夹，双击 `Install-Windows.cmd`。**macOS / Linux** 在该文件夹运行 `python3 install.py`。安装器只复制选定工具的技能，升级时备份旧版。若只给某个项目安装，在解压出的技能目录运行 `python3 install.py --agent claude-code --project "项目根目录的完整路径"`。

<details>
<summary>生成新图所需的环境和手动安装</summary>

绘图需要助手能读写项目文件、运行 Python 3.9+，以及可嵌入的静态 TrueType 字体。让助手在当前 Python 环境按技能目录的 [requirements.txt](requirements.txt) 安装依赖。Windows 可以在技能目录运行以下命令，不需要 WSL。

```powershell
py -3 -m pip install -r requirements.txt
py -3 -X utf8 studio/build.py assets/selection.scene.json --out "试用 图/Figure.html" --proof --launcher "试用 图/StartStudio.cmd"
```

手动安装时将整个 `research-figure-studio` 文件夹放到工具的技能目录。Claude Code 用 `~/.claude/skills/`，Codex 用 `~/.agents/skills/`，安装器也能识别已有的 `~/.codex/skills/` 副本。Windows 的 `~` 指用户主目录。如果工具只允许对话，使用下方的通用 Agent 改图方式。

</details>

安装后新开会话，附上论文 PDF 或 LaTeX 工程。有实现代码、实测样本或投稿模板时可以一起提供。无需预先写图注。

```text
请用 research-figure-studio 通读这篇论文，参考同领域前作的框架图。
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

**直接打开 HTML** 就能给 WorkBuddy 等助手发改图任务。选中对象，在底部选 **通用 Agent**，按 `Ctrl+K` 或 `⌘K` 输入要求。

```text
去掉这两个模块的边框，加一点浅灰阴影，保留我调过的位置。
```

1. 回车，点 **复制任务** 发给助手，也可以下载 JSON。保留当前弹窗。
2. 粘贴助手返回的 JSON，或点 **打开回复文件**。
3. 点 **预览修改** 对照前后差异，确认后再应用。可以整次撤销。

**想直接在编辑器里提交？** 完整解压编辑器包，Windows 双击 `StartStudio.cmd`，macOS 双击 `StartStudio.command`，Linux 运行 `sh StartStudio.sh`。请保留旁边的 `StartStudio.py`。启动器需要 Python 3.9+，也可以直接运行 `py -3 StartStudio.py` 或 `python3 StartStudio.py`。

用文件夹按钮打开自己的 HTML，在底部选择已登录的 **Codex CLI** 或 **Claude Code CLI**，选中对象后输入要求并回车。需使用支持相关参数的新版 CLI 和 ChatGPT 或 Claude.ai 登录。编辑器发起独立请求，消耗所选账户额度，无需另填 API Key。选区包含标签、样式和位置，点击选区名可核对。手调字段若有冲突，会先显示差异。其他助手目前使用上面的文件或剪贴板交换。[查看接入细节](skills/research-figure-studio/references/connected-editor.md)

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
