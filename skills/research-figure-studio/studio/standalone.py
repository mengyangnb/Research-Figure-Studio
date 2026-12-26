# Shared geometry above. Only standard-library imports are used.
import argparse
import sys

# Redirected Windows stdout can use a legacy codepage even for Unicode project names.
if __name__=="__main__" and sys.platform=="win32" and hasattr(sys.stdout,"reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
import base64
import json
from pathlib import Path


def unpack(value):
    return base64.b64decode(value).decode("latin1")


def export(doc, resources, template, name, editor):
    fonts, pictures = resources["faces"], resources["pictures"]
    scene = render_model(doc, fonts)
    for node, reason, detail in layout_review(doc, scene):
        if reason in ("glyph","anchor"):
            raise ValueError(f"Review {node} ({reason}): {detail}")
        print(f"Review {node} ({reason}): {detail}")
    outputs = {
        ".svg": as_svg(doc, scene, fonts, pictures).encode("utf-8"),
        ".pdf": as_pdf(doc, scene, fonts, pictures).encode("latin1")
    }
    if editor:
        content = json.dumps({"doc":doc, "resources":resources, "authorEdits":AUTHOR_EDITS}, ensure_ascii=False, separators=(",",":"))
        content = content.replace("&","\\u0026").replace("<","\\u003c").replace(">","\\u003e")
        html = base64.b64decode(template).decode("utf-8")
        marker = "__STUDIO_"+"PAYLOAD__"
        if html.count(marker)!=1:
            raise RuntimeError("Editor template is incomplete")
        outputs[".html"] = html.replace(marker,content).encode("utf-8")
    base=Path(name)
    base.parent.mkdir(parents=True,exist_ok=True)
    for ext in outputs:
        target=Path(str(base)+ext)
        if target.exists() or target.is_symlink():
            raise FileExistsError(f"{target} exists. Use --out with a new name.")
    for ext, content in outputs.items():
        target=Path(str(base)+ext)
        with target.open("xb") as f:
            f.write(content)
        print(target)


def main():
    parser=argparse.ArgumentParser(description="Render the named figure objects. No third-party packages are needed.")
    parser.add_argument("--out",type=Path,default=Path(__file__).with_suffix("").with_name(Path(__file__).stem+"-render"))
    parser.add_argument("--editor",action="store_true",help="Also write a portable HTML editor")
    args=parser.parse_args()
    doc=build_figure()
    adjust(doc)
    export(doc, RESOURCES, EDITOR_TEMPLATE, args.out, args.editor)
