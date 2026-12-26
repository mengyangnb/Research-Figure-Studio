# Research Figure Studio 2.0

[中文](../README.md) · [Download the editor and seven examples](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/Research-Figure-Studio-Editor.zip) · [Download just the Codex skill](https://github.com/mengyangnb/Research-Figure-Studio/releases/download/v2.0.0/research-figure-studio.zip)

Turn a paper into an editable method figure. Drag a module, follow a connection back to its source, or change a single cell. Save the HTML for your next revision and export Python, SVG or PDF. The editor interface and detailed guides are in Chinese.

![A single feature cell selected in the tree crown segmentation example](editor-v2.png)

## Start with a figure

Unzip the editor package and open `离线编辑版/BalSAM.html` in a browser. Double-click a feature cell, change its fill, and undo. If a label covers the cell, hold Option or Alt while double-clicking. Right-click to choose a layer. Open **构图** to compare three layouts. Select a connected object and click **沿箭头核对** to inspect its inputs and outputs. Use **保存编辑版** to download a copy you can reopen.

Manual editing and export run offline. For natural-language changes on macOS, open `双击启动.command` with Python 3.9+ and a local Codex installation signed in through ChatGPT. Select an object, press Command-K and ask for a small change. Review the proposed changes before applying them. The launcher starts a separate Codex request using your account quota and the relevant selection context. It requires no extra API key and does not inherit the current chat.

## Start with a manuscript

Extract `research-figure-studio.zip` into `~/.codex/skills/` so the entry point is `~/.codex/skills/research-figure-studio/SKILL.md`. Open a new Codex conversation, attach your paper and optionally provide code, authorized sample data or a paper template.

```text
$research-figure-studio Read my manuscript and study how related papers depict
the core operation. Follow a concrete example from input to output. Show where
my method changes the result. Check the code if available and label illustrative
data. Deliver three layouts in one editable HTML, open the recommended one,
and include a preview, caption, standalone Python, SVG and PDF.
```

The [composition guide](../skills/research-figure-studio/references/composition.md) covers the reference atlas, alternative layouts, print-size review and rollback. The editor includes 47 scientific graphics and 14 basic components. Check [manuscript bindings](../skills/research-figure-studio/references/connected-editor.md) before sharing. Your own HTML and Python files can retain excerpts and project materials.

![Three layouts tracking the same feature cell](plan-review.png)

## Gallery

The editor bundle includes the following redraws based on public papers in [PaperBananaBench](https://huggingface.co/datasets/dwzhu/PaperBananaBench). BalSAM was drawn without the source figure or caption. The other four were refined after the original illustrations were revealed. The examples illustrate mechanisms. Their imagery and traces are schematic.

| Editable file | Focus | Preview |
| --- | --- | --- |
| `BalSAM.html` | [Tree crown segmentation](https://proceedings.neurips.cc/paper_files/paper/2025/hash/0cb66bdf0e43571eea2c3527d13fd3fd-Abstract-Conference.html) | [RGB and elevation](gallery/BalSAM.png) |
| `Retrv-R1.html` | [Multimodal retrieval](https://proceedings.neurips.cc/paper_files/paper/2025/hash/fac28e6ecee78ddcaa938d10bc90cf50-Abstract-Conference.html) | [Content and relation tokens](gallery/Retrv-R1.png) |
| `MoE-Gyro.html` | [Gyroscope signal recovery](https://proceedings.neurips.cc/paper_files/paper/2025/hash/ebb46358ffb50894f37b9263bbbb1d69-Abstract-Conference.html) | [Two experts](gallery/MoE-Gyro.png) |
| `XDiff3D.html` | [3D semantic segmentation](https://proceedings.neurips.cc/paper_files/paper/2025/hash/6dd9a73945e3909810ec2c259fc27bb2-Abstract-Conference.html) | [Training and inference](gallery/XDiff3D.png) |
| `PRLD.html` | [Image fusion](https://proceedings.neurips.cc/paper_files/paper/2025/hash/7921c529626c3ef26cc3308c6b73f070-Abstract-Conference.html) | [Alternating updates](gallery/PRLD.png) |

![Content and relation tokens in a multimodal retrieval example](gallery/Retrv-R1.png)

## Build a teaching example from source

From the repository root, use an embeddable TrueType font and a fresh output directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 skills/research-figure-studio/assets/visibility.py output/ridge
```

Open `output/ridge/Figure.html`. The [terrain script](../skills/research-figure-studio/assets/visibility.py) computes which rays reach the target. For another runnable example, see [sliding windows](../examples/window/README.md).

![Tracing three observations of one surface point](visibility.png)

[Lucide license](../skills/research-figure-studio/studio/LUCIDE-LICENSE.txt) · [PScript license](../skills/research-figure-studio/studio/PSCRIPT-LICENSE.txt)
