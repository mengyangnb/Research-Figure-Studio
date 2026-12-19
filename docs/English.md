# Research Figure Studio

[中文](../README.md) · [Download the editor](https://github.com/mengyangnb/Research-Figure-Studio/releases/latest/download/Research-Figure-Studio-Editor.zip) · [Download the Codex skill](https://github.com/mengyangnb/Research-Figure-Studio/releases/latest/download/research-figure-studio.zip)

Turn a manuscript into a figure you can edit down to an individual cell. Keep the HTML file for future revisions. Export a standalone Python script, grouped SVG, or PDF for publication. The editor UI and the detailed guides are in Chinese.

![An editable mean-pooling diagram](editor.png)

## Try it without a model

Unzip the editor package and open `离线编辑版/MeanPooling.html` in your browser. Double-click a cell to change its fill. Drag the pooling block to see attached lines follow it. Use **保存编辑版** to save a new editable HTML file. The package includes a second example, time alignment, and the separate Codex skill archive.

## Work from a paper

Install the [skill directory](../skills/research-figure-studio) at `~/.codex/skills/research-figure-studio/`. In a new Codex session, attach your manuscript and the code or outputs you are allowed to share.

> Use $research-figure-studio to read the manuscript, check the implementation and study relevant method figures. Trace a single example through the novel operation. Label schematic data. Return an editable HTML file, a short caption, standalone Python, SVG and PDF.

The macOS launcher `双击启动.command` enables selection-based revisions through a local Codex installation signed in with ChatGPT. It uses a separate request and your account quota. Review the selected text and context before submitting. Manual editing and file export work offline. Source files may include project data and manuscript excerpts. Check them before sharing.

## Reproduce the example

![Nine computed sampling positions](window.gif)

From the repository root, use Python 3.9 or newer with an embeddable TrueType font family. Install Liberation or DejaVu fonts on Linux if needed.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 examples/window/draw.py --row 2 --col 2 --out output/center
python3 -I -S output/center/Figure.py --out output/replay/Figure --editor
```

The [drawing script](../examples/window/draw.py) instantiates four primitives six times. The center response equals 10. The [nine-frame example](../examples/window/animate.py) recomputes and verifies each position. The catalog includes 47 research primitives, 14 basic components and eight palettes. The original slide deck and private manuscript examples are excluded.
