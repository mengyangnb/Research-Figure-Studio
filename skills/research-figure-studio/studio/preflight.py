"""Read exactly the text and retained bindings an editor will check before export.

A binding is an author's assertion. Passing it does not establish scientific
truth. Separate a mismatch from a missing excerpt and from a literal mention.
"""
import re

import drawing


def literal(s):
    for key, value in ((r"\Omega", "Ω"), (r"\Delta", "Δ"), (r"\rightarrow", "→"),
                       (r"\to", "→"), (r"\mathbf", ""), ("−", "-"), ("–", "-")):
        s = s.replace(key, value)
    return re.sub(r"[,\s{}$*]", "", s)


def label(node):
    text = node.get("text", "")
    parts = node.get("parts", {})
    if not text or not any("text" in part for part in parts.values()):
        return text
    counters = {"run": 0, "sub": 0, "sup": 0}

    def take(kind, value):
        counters[kind] += 1
        return parts.get(kind + str(counters[kind]), {}).get("text", value)

    lines = []
    for line in text.split("\n"):
        start, out = 0, ""
        for m in re.finditer(r"\*([^*\n]+)\*|([_^])\{([^}\n]+)\}", line):
            if start < m.start():
                out += take("run", line[start:m.start()])
            if m[1]:
                out += "*" + take("run", m[1]) + "*"
            else:
                out += m[2] + "{" + take("sub" if m[2] == "_" else "sup", m[3]) + "}"
            start = m.end()
        lines.append(out + (take("run", line[start:]) if start < len(line) else ""))
    return "\n".join(lines)


def owner(port):
    return port.split(".")[0].split("--")[0]


def audit(doc, mentions=True):
    """Return stable identifiers and human-readable evidence issues for one rendering."""
    checks = doc.get("manuscript", {}).get("checks", [])
    if not checks:
        return []
    nodes = {v["id"]: v for v in doc["nodes"]}
    children = {}
    for n in doc["nodes"]:
        if n["kind"] == "label" and n.get("parent"):
            children.setdefault(n["parent"], n)
    missing = drawing.operator_inputs(doc)

    def display(n):
        if n["kind"] == "label":
            return label(n)
        if n["kind"] == "link":
            return owner(n["a"]) + (" → " if n.get("arrow", 3.4) > 0 else " — ") + owner(n["b"])
        title = n.get("alias") or label(n) or label(children.get(n["id"], {})) or n["id"]
        return re.sub(r"[_^]\{([^}]+)\}", r"\1", title.replace("*", "")).replace("_", " ")

    def hidden(k):
        return k not in nodes or nodes[k].get("hidden")

    def violation(r):
        ids = r["ids"]
        if any(hidden(k) for k in ids):
            return "hidden", "关联对象已移除或隐藏"
        if not r.get("excerpt"):
            return "unlocated", "原文中未定位依据"
        if r.get("edge"):
            n = nodes[ids[0]]
            if n["kind"] != "link" or [owner(n[k]) for k in ("a", "b")] != r["edge"]:
                return "edge", "数据流方向或端点与核对表不符"
            if r.get("directed") and not n.get("arrow", 3.4) > 0:
                return "arrow", "关键连接线缺少表示方向的箭头"
            if any(hidden(k) for k in r["edge"]):
                return "endpoint", "连接线端点已隐藏或移除"
            for pin, end in zip(r.get("pins", []), ("a", "b")):
                if pin and pin != n[end].split(".")[0]:
                    return "pin", "同一对象内的连接位置已变，请核对行列或通道"
        else:
            text = literal(" ".join(display(nodes[k]) for k in ids))
            if r.get("equation"):
                if text != literal(r["equation"]):
                    return "equation", "符号或运算顺序与记录不符"
            else:
                terms = [t for t in r.get("require", []) if literal(t) not in text]
                if terms:
                    return "phrase", "请核对 " + "、".join(terms)
        if r.get("inputs"):
            absent = [k for k in missing.get(ids[0], []) if k in r["inputs"]]
            if absent:
                return "input", "缺少直接输入 · " + "、".join(absent)
        if any(s.get("status") == "conflict" for s in r.get("sources", [])):
            return "conflict", "实现与图文有差异，请核对"

    results = []
    for i, r in enumerate(checks):
        if not mentions and r.get("mode") == "mention":
            continue
        problem = violation(r)
        if problem:
            results.append(dict(ids=r["ids"], rule=i, name=r.get("name", str(i+1)),
                                code=problem[0], warning=problem[1], literal=r.get("mode") == "mention"))
    return results


def validate(doc, strict=False, emit=print):
    """Check the working edition and the paired column width if one exists."""
    from paper import alternate
    issues = []
    checks = doc.get("manuscript", {}).get("checks", [])
    if strict and not any(r.get("mode") != "mention" for r in checks):
        raise ValueError("Supply explicit manuscript bindings with --strict-evidence")
    views = [("active", doc)]
    if checks and doc.get("publication"):
        views.append(("alternate", alternate(doc, 1 - doc["publication"]["at"])))
    for view, current in views:
        for issue in audit(current):
            emit("Check evidence", view, "/".join(issue["ids"]), issue["name"], issue["code"], issue["warning"])
            issues.append(dict(issue, view=view))
    if strict and any(not issue["literal"] for issue in issues):
        raise ValueError("Review the manuscript checks before publishing. Keep unresolved conflicts documented.")
    return issues
