<p align="center">
  <a href="https://mengyangnb.github.io/Research-Figure-Studio/?lang=en"><img src="one-small-change.png" width="100%" alt="▶ Watch the film · One Small Change · 00:29"></a><br>
  <a href="https://mengyangnb.github.io/Research-Figure-Studio/?lang=en"><strong>▶ Watch the film · One Small Change</strong> &nbsp;·&nbsp; 00:29</a>
</p>

<h1 align="center">Research Figure Studio</h1>

<p align="center"><strong>Give Codex a paper. Get a figure you can edit down to a single cell.</strong></p>

<p align="center">
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/tag/v2.0.0"><img alt="Release 2.0.0" src="https://img.shields.io/badge/release-v2.0.0-12665F"></a>
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/research-figure-studio.zip"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-223343"></a>
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip"><img alt="Offline HTML editor" src="https://img.shields.io/badge/HTML-offline_editor-326D97"></a>
  <img alt="Python, SVG and PDF exports" src="https://img.shields.io/badge/export-Python_%C2%B7_SVG_%C2%B7_PDF-805C96">
</p>

<p align="center"><a href="#gallery">Gallery</a> &nbsp;·&nbsp; <a href="#quick-start">Quick start</a> &nbsp;·&nbsp; <a href="#editing">Editing</a> &nbsp;·&nbsp; <a href="#workflow">Workflow</a> &nbsp;·&nbsp; <a href="../README.md">中文</a></p>

<p align="center">
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip"><b>Download the editor and 7 examples</b></a> &nbsp; / &nbsp;
  <a href="https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/research-figure-studio.zip"><b>Get the Codex skill</b></a>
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

[Download the editor bundle](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip). Open `离线编辑版/MeanPooling.html` in your browser. Double-click the third cell of the second row, change its color, then open **构图 → 同步对读** to trace the same cell across three layouts. Manual edits and exports work offline. The interface and detailed guides are in Chinese.

### Draw from your paper

Ask Codex to install the skill.

```text
Install skills/research-figure-studio from https://github.com/mengyangnb/Research-Figure-Studio.
Check Python dependencies and embeddable fonts. Keep my existing figure projects.
```

For manual installation, extract the [skill archive](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/research-figure-studio.zip) into `~/.codex/skills/` so that `~/.codex/skills/research-figure-studio/SKILL.md` exists. The editor bundle already includes this archive. Start a fresh Codex session and attach your paper, plus any code, sample data or publication template you want to use.

```text
$research-figure-studio Read my manuscript and study how related papers depict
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

For natural-language editing on macOS, open `双击启动.command` with Python 3.9+ and a local Codex installation signed in through ChatGPT. Load your HTML, select the objects and press Command-K.

```text
Remove the outlines from the selected modules and add a subtle shadow.
Keep their positions unchanged.
```

Review changes to any fields you edited manually. The launcher starts an independent request with the relevant selection context. It uses your Codex quota, requires no additional API key and does not inherit this chat.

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
