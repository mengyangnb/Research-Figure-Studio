# 深度学习科研素材库

先读懂方法中的关键动作，再按动作选部件。这里的 47 个原生图形、53 页主题索引和 8 组配色可以离线使用。编辑器另有 14 个基础组件。稿件只需要一次取样时，选一个局部表示即可，不必把整个网络铺满。模板提供视觉方法，不提供本稿的实验依据。盲测只用允许的工具与材料，不访问额外原页。

## 按关系检索

```sh
python3 "$SK/studio/materials.py" 卷积
python3 "$SK/studio/materials.py" 52
python3 "$SK/studio/materials.py" --pages Swin
python3 "$SK/studio/materials.py" --palette
```

[全部组件校样](materials.png)中的英文名对应命令行键。`--pages` 返回页号、主题、适合复用的结构和组件名。原页图库只在本机配置。优先使用 `--folder`，其次读取 `~/.config/research-figure-studio/materials.json` 中匹配模板摘要的 `folder` 与 `sha256`，最后查找 `~/.local/share/research-figure-studio/<模板摘要>/预览`。移动目录后可加 `--folder "科研素材库所在的目录"`。无原始模板也能制作图稿。需要参考前人论文时另读已授权的原文方法图与图注。

| 稿件中的问题 | 先看哪些部件 | 根据本稿调整 |
|---|---|---|
| 多路表示为什么可以对齐 | `bands`、`pairing`、`sheets` | 共享的空间或索引，投影和真实的尺度差 |
| 哪些位置被采样或被保留 | `pool`、`snake`、`windows`、`remap` | 坐标来自算法，输入和输出的选择用同一色或轮廓 |
| 映射到另一个空间后仍需追踪位置 | `patches`、`restore`、`graphseq` | 行优先或列优先，源和目标之间是否包含重排 |
| 如何关联条件或训练数据 | `bank`、`teacher`、`adversary` | 区分前向、监督、更新，保留训练之外是否可见的条件 |
| 核心是跨尺度、层级或通道相互作用 | `pyramid`、`bridge`、`weights`、`join` | 区分尺度与通道轴。加和、拼接和条件权重的符号须按论文定义 |
| 核心是循环与时序 | `state`、`bidir`、`series`、`circular` | 按正文调整滞后、方向、共享权重与初态 |

## 让 Agent 直接画

```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path(SK) / "studio"))
from materials import place, search, palettes

print(search("窗口"))
# 每次返回独立节点。x,y 是中心点，width 为印刷 pt。等比放缩。
node = place("patches", "ordered", 95, 45, width=107, fill="#337FB8",
             accent="#B92531", stroke="#22394C", alias="Patch order")
nodes.append(node)
print([m["id"] for m in node["marks"]])
# 图中九格按行展开，第五格和序列中第五项保持一致。
node["parts"] = {"mapr2c2":{"fill":"#986431"}, "token5":{"fill":"#986431"}}
```

单独导出结构数据用 `python3 "$SK/studio/materials.py" --node patches --id ordered --at 95 45 --width 107`。将返回值加入 `scene.json` 的 `nodes`。连接到 `ordered--token5.s` 等明确位置。附加文字与公式用父级跟随的原生 `label`，图中的科学依赖另建绑定两端的 `link`。部件内部的引线、端点、示意单元是可分别设置的局部图元。要改内部拓扑，可调整 [生成函数](../studio/materials.py) 的项目副本，或按标识移除和重建相关图元。单改颜色或拖一格不会重算算法、统计或其他节点。

单图不要同时套入多组对比色。作者已有角色配色时直接传 `fill`、`accent` 和 `stroke`。`palettes()` 给出第 53 页的 46 个色块，按原行列组成八组，其中一个色号出现两次。定量色标另按真实数据选取。

## 作者亲自修改

工具栏点“组件”，可按名称、类别、关键字或页码搜。选择“自动寻找空位”或指定下次点击位置。选中整体可改基础色、强调色、轮廓色。双击某个面、点或格子，可在“图元”下拉框精确选取对象、改色或按 pt 偏移。在颜色下方展开“模板色卡”。保存编辑版保留后续修改能力。Python、SVG、PDF 由同一份文档输出。原始幻灯片不会打包进新画布。

已有项目优先打开原编辑文件。需要一个刻意留空的练习画布时可用下列命令。

```sh
printf '%s\n' '{"name":"Figure","width":496.063,"height":225,"nodes":[]}' > work/empty.json
python3 "$SK/studio/build.py" work/empty.json --empty --out work/Studio.html
```

## 来历和边界

- [几何与色表](../studio/plates.json)记录用户提供的 53 页深度学习绘图模板的摘要值、17 组经挑选的几何、组号、形状号和色块编号。印刷版统一了颜色与线宽，立体图形拆为面，个别原有悬空引线按窗口边界重连。另 30 个部件按相关页的结构用代码重新设计，属于局部示意，不是整页复刻。多页可以共用一个部件。
- [主题表](../studio/topics.json)只含整理后的检索词与用法。完整原件、作者参考图片、归档的论文和个人路径不进入可分发技能。原页预览供本地取材，含第三方示例。需要发表时重新核实来源和许可。不要将示意缺陷、示意注意力或原文结果图作为自己测得的结果。
- 需要盘点另一本 PPTX 时，先用 `python3 "$SK/scripts/extract_shapes.py" "模板.pptx" --slide 52` 查 XML 部件及组合编号。此处 `--slide` 指 XML 部件序号，须核对放映顺序。`--extract 新文件.json` 仅对原始版本启用，摘要不符时需重新审查组号。提取器只读选定的形状，不能无损转换任意 PPTX 的文字、图像、复杂效果或动画。
