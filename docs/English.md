<p align="center">
  <a href="https://mengyangnb.github.io/Research-Figure-Studio/?lang=en"><img src="one-small-change.png" width="100%" alt="▶ Watch the film · One Small Change · 00:29"></a><br>
  <a href="https://mengyangnb.github.io/Research-Figure-Studio/?lang=en"><strong>▶ Watch the film · One Small Change</strong> &nbsp;·&nbsp; 00:29</a>
</p>

<h1 align="center">Research Figure Studio</h1>

<p align="center"><strong>Give your agent a paper. Get a figure you can edit down to a single cell.</strong></p>

<p align="center">Windows · macOS · Linux &nbsp; / &nbsp; Codex · Claude Code · WorkBuddy · Cursor · Gemini CLI · Copilot · OpenCode</p>

<p align="center">
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/tag/v2.1.0"><img alt="Release 2.1.0" src="https://img.shields.io/badge/release-v2.1.0-12665F"></a>
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/research-figure-studio.zip"><img alt="Agent Skill" src="https://img.shields.io/badge/Agent-Skill-223343"></a>
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/Research-Figure-Studio-Editor.zip"><img alt="Offline HTML editor" src="https://img.shields.io/badge/HTML-offline_editor-326D97"></a>
  <img alt="Python, SVG and PDF exports" src="https://img.shields.io/badge/export-Python_%C2%B7_SVG_%C2%B7_PDF-805C96">
</p>

<p align="center"><a href="#gallery">Gallery</a> &nbsp;·&nbsp; <a href="#quick-start">Quick start</a> &nbsp;·&nbsp; <a href="#editing">Editing</a> &nbsp;·&nbsp; <a href="#workflow">Workflow</a> &nbsp;·&nbsp; <a href="../README.md">中文</a></p>

<p align="center">
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/Research-Figure-Studio-Editor.zip"><b>Download the editor and 7 examples</b></a> &nbsp; / &nbsp;
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/research-figure-studio.zip"><b>Get the agent skill</b></a>
</p>

<p align="center">
  <a href="editor-v2.png"><img src="editing.gif" width="100%" alt="Recolor a single cell, drag a module with its arrows attached, then undo the move and keep the new color."></a><br>
  <sub>Recolor a single cell, drag a module with its arrows attached, then undo the move and keep the new color.</sub>
</p>

<a id="gallery"></a>

## Gallery

The demo above shows **tree crown segmentation**. Follow one crown from the aerial image and elevation map to the feature sum. [Full figure](gallery/BalSAM.png) · [Paper](https://proceedings.neurips.cc/paper_files/paper/2025/hash/0cb66bdf0e43571eea2c3527d13fd3fd-Abstract-Conference.html) · `BalSAM.html`

Click any figure to enlarge it. Open the matching HTML in the editor bundle’s `离线编辑版` folder to edit it.

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>Multimodal retrieval · Retrv-R1</strong><br><br>
      <a href="gallery/Retrv-R1.png"><img src="gallery/Retrv-R1.png" width="100%" alt="Find the blue mug with two stripes, then trace its content and relation tokens."></a><br><br>
      Find the blue mug with two stripes, then trace its content and relation tokens.<br>
      <sub><a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/fac28e6ecee78ddcaa938d10bc90cf50-Abstract-Conference.html">Paper</a> · <code>Retrv-R1.html</code></sub>
    </td>
    <td width="50%" valign="top">
      <strong>Gyroscope signal recovery · MoE-Gyro</strong><br><br>
      <a href="gallery/MoE-Gyro.png"><img src="gallery/MoE-Gyro.png" width="100%" alt="Orange shows over-range recovery. Blue marks low-amplitude denoising."></a><br><br>
      Orange shows over-range recovery. Blue marks low-amplitude denoising.<br>
      <sub><a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/ebb46358ffb50894f37b9263bbbb1d69-Abstract-Conference.html">Paper</a> · <code>MoE-Gyro.html</code></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong>3D semantic segmentation · XDiff3D</strong><br><br>
      <a href="gallery/XDiff3D.png"><img src="gallery/XDiff3D.png" width="100%" alt="Separate training-only diffusion features from the point cloud path used at inference."></a><br><br>
      Separate training-only diffusion features from the point cloud path used at inference.<br>
      <sub><a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/6dd9a73945e3909810ec2c259fc27bb2-Abstract-Conference.html">Paper</a> · <code>XDiff3D.html</code></sub>
    </td>
    <td width="50%" valign="top">
      <strong>Image fusion · PRLD</strong><br><br>
      <a href="gallery/PRLD.png"><img src="gallery/PRLD.png" width="100%" alt="Trace how the two lighthouse views contribute brightness and detail."></a><br><br>
      Trace how the two lighthouse views contribute brightness and detail.<br>
      <sub><a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/7921c529626c3ef26cc3308c6b73f070-Abstract-Conference.html">Paper</a> · <code>PRLD.html</code></sub>
    </td>
  </tr>
</table>

All five diagrams are redraws based on public papers in [PaperBananaBench](https://huggingface.co/datasets/dwzhu/PaperBananaBench). BalSAM was drawn without its original figure or caption. The other four were refined after the originals were revealed. Samples and waveforms are illustrative.

<a id="quick-start"></a>

## Quick start

### Try a local edit

[Download the editor bundle](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/Research-Figure-Studio-Editor.zip). Open `离线编辑版/MeanPooling.html` in your browser. Double-click the third cell of the second row, change its color, then open **构图 → 同步对读** to trace the same cell across three layouts. Manual edits and exports work offline. The interface and detailed guides are in Chinese.

### Draw from your paper

[Download the skill ZIP](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.1.0/research-figure-studio.zip), also included in the editor bundle. For [WorkBuddy](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market), use **Skills → Add skill → Upload skill** with the small ZIP.

For other tools, extract the skill. In the folder containing `SKILL.md`, double-click `Install-Windows.cmd` on Windows or run `python3 install.py` on macOS or Linux. Choose Claude Code (1), WorkBuddy (2), Codex (3), Cursor (4), Gemini CLI (5), GitHub Copilot (6), OpenCode (7), or the shared Agent Skills location (8). The installer backs up previous installs. It does not install Python dependencies. Use a file-enabled agent with Python 3.9+, [dependencies](../requirements.txt) and editable TrueType fonts.

Start a fresh session and attach your manuscript. Invoke `/research-figure-studio` in [Claude Code](https://code.claude.com/docs/en/skills), `$research-figure-studio` in [Codex](https://developers.openai.com/codex/skills/), or ask your agent to use the skill by name.

```text
Use research-figure-studio. Read my manuscript and study how related papers depict
the core operation. Follow a concrete example from input to output. Show where
my method changes the result. Check the code if available and label illustrative
data. Deliver three layouts in one editable HTML, open the recommended one,
and include a preview, caption, standalone Python, SVG and PDF.
```

For a quick first pass, ask for one draft and skip multi-round review. To revise an existing figure, attach your latest HTML.

| Output | Use |
| --- | --- |
| `Figure.html` | Save a fresh editable copy with **保存编辑版**. Reopen that copy next time. |
| `Figure.py` | Redraw the figure using the Python standard library. Keep original experiment code for reproducing data. |
| `Figure.svg` | Edit groups and text in vector software. Check fonts when switching devices. |
| `Figure.pdf` | Place the figure in your manuscript and inspect line weights at final size. |

<a id="editing"></a>

## Editing

![Following one cell across three compositions](plan-review.png)

| Task | Action |
| --- | --- |
| Change layout | Open **构图** and switch the whole layout or transfer a single region. |
| Select a small element | Double-click a cell or vector shape. Hold Option or Alt to reach a cell behind a label. Right-click to pick a layer. |
| Check a dependency | Drag a connected module. Select an output and click **沿箭头核对** to trace inputs and destinations. |
| Add a component | Search **组件** for 47 scientific graphics and 14 basic components. [Component sheet](../skills/research-figure-studio/references/materials.png) |
| Prepare for print | Set shared styles in **全图样式**, then check column width in **投稿排版**. |

Open the HTML and choose **通用 Agent** for WorkBuddy or any chat assistant. Select an object, press Ctrl-K or Command-K and describe the change.

```text
Remove the outlines from the selected modules and add a subtle shadow.
Keep their positions unchanged.
```

Press Enter, copy the task to your assistant and keep the dialog open. Paste or import the JSON reply. Preview the change before accepting it. Nothing is submitted automatically.

For direct editing, extract the full bundle and keep `StartStudio.py` beside the launcher. Use `StartStudio.cmd` on Windows, `StartStudio.command` on macOS or `sh StartStudio.sh` on Linux. Choose a recent local Codex CLI (ChatGPT sign-in) or Claude Code CLI (Claude.ai sign-in). This requires Python 3.9+. Each submission uses the selected account’s quota and starts with the selection context, independent of your current chat. No additional API key is required.

<a id="workflow"></a>

## From manuscript to figure

Read the method, study related work, and follow a concrete example from input to output. Compare alternatives at print size for fidelity, emphasis on the contribution, concision, readability and aesthetics. Check arrows, equations and implementation details against the source.

![Three cameras, a single target and two valid observations](visibility.png)

Why do only two values contribute to the mean? Camera A hits the ridge before the target. B and C have a clear line of sight, so the result is (9 + 5) / 2 = 7. Inspect the geometry in `Visibility.html`.

The [composition guide](../skills/research-figure-studio/references/composition.md) covers the atlas of aggregate measurements from 298 references, 14 close readings, independent review and rollback. Check [source bindings](../skills/research-figure-studio/references/connected-editor.md) before sharing. HTML and Python exports may contain manuscript excerpts and project assets.

<details>
<summary><strong>Reproduce the terrain example from source</strong></summary>

From the repository root, use an embeddable TrueType font and a fresh output directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 skills/research-figure-studio/assets/visibility.py output/ridge
```

Open `output/ridge/Figure.html`. The [terrain script](../skills/research-figure-studio/assets/visibility.py) computes which rays reach the target. For another runnable example, see [sliding windows](../examples/window/README.md).

</details>

[Lucide license](../skills/research-figure-studio/studio/LUCIDE-LICENSE.txt) · [PScript license](../skills/research-figure-studio/studio/PSCRIPT-LICENSE.txt)
