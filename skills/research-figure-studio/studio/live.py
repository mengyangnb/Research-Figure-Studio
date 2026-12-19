#!/usr/bin/env python3
"""Serve existing figure documents or bundle them into a portable macOS launcher."""
from pathlib import Path
import argparse
import base64
import json
import sys
import zlib
from build import safe_json, template
from handoff import read_payload
from live_runtime import serve,server_options

ROOT=Path(__file__).resolve().parent

def snapshots(files):
    projects=[]
    for src in files:
        obj=read_payload(src)
        # Import data only. Never include executable script from an arbitrary input file.
        title=obj["doc"].get("name") or Path(src).stem
        projects.append([title,safe_json(obj)])
    return projects

def bundle(projects,frame,target):
    code=(ROOT/"codex_bridge.py").read_text(encoding="utf-8")+"\n"+(ROOT/"live_runtime.py").read_text(encoding="utf-8").replace("from codex_bridge import CodexBridge,RequestError","")
    data=json.dumps({"frame":frame,"projects":projects},ensure_ascii=False,separators=(",",":")).encode("utf-8")
    packed=base64.b64encode(zlib.compress(data,8)).decode("ascii")
    body=code+"\nlaunch_embedded('''\n"+"\n".join(packed[k:k+1024] for k in range(0,len(packed),1024))+"\n''')\n"
    compile(body,str(target),"exec")
    # Execute a fixed launcher, never interpolating filenames or prompts into a shell.
    head="""#!/bin/zsh
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if ! command -v python3 >/dev/null; then
  echo "需要 Python 3.9 或更高版本。仍可直接使用离线 HTML。"
  exit 1
fi
exec python3 -I -B - "$@" <<'__FIGURE_STUDIO_9D01__'
"""
    target=Path(target)
    if target.suffix!=".command":raise ValueError("Use a .command filename")
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("x",encoding="utf-8",newline="\n") as f:
        f.write(head+body+"__FIGURE_STUDIO_9D01__\n")
    target.chmod(0o700)
    print(target)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("projects",nargs="+",type=Path)
    p.add_argument("--bundle",type=Path,help="Create a .command containing editor, local server, and projects, then exit")
    server_options(p)
    args=p.parse_args()
    try:
        files=snapshots(args.projects)
        frame=template()
        if args.bundle:bundle(files,frame,args.bundle)
        else:serve([(n,frame.replace("__STUDIO_PAYLOAD__",v).encode("utf8")) for n,v in files],args)
    except (OSError,ValueError,KeyError) as exc:
        sys.exit(f"无法打开图稿，{exc}")
