#!/usr/bin/env python3
"""Serve existing figure documents or bundle them into a portable Windows, Linux or macOS launcher."""
from pathlib import Path
import argparse
import base64
import json
import sys

# Redirected Windows stdout can use a legacy codepage even for Unicode project names.
if __name__=="__main__" and sys.platform=="win32" and hasattr(sys.stdout,"reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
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

WINDOWS=r"""@echo off
setlocal DisableDelayedExpansion
where py.exe >nul 2>nul
if not errorlevel 1 (
  py -3 -I -B -X utf8 "%~dpn0.py"
  goto done
)
where python.exe >nul 2>nul
if not errorlevel 1 (
  python -I -B -X utf8 "%~dpn0.py"
  goto done
)
python3 -I -B -X utf8 "%~dpn0.py"
:done
if errorlevel 1 (
  echo Install Python 3.9+ and extract all files before starting.
  pause
  exit /b 1
)
"""
UNIX="""#!/bin/sh
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
exec python3 -I -B -X utf8 "${0%.*}.py" "$@"
"""

def wrapper(target):
    win=target.suffix==".cmd"
    with target.open("x",encoding="ascii",newline="\r\n" if win else "\n") as f:
        f.write(WINDOWS if win else UNIX)
    if not win:target.chmod(0o755)

def bundle(projects,frame,target):
    code=(ROOT/"codex_bridge.py").read_text(encoding="utf-8")+"\n"+(ROOT/"live_runtime.py").read_text(encoding="utf-8").replace("from codex_bridge import CodexBridge,ClaudeBridge,RequestError","")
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
    if target.suffix in (".py",".cmd",".sh"):
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists() or target.is_symlink():raise FileExistsError(str(target))
        with target.with_suffix(".py").open("x",encoding="utf-8",newline="\n") as f:
            f.write(body)
        if target.suffix!=".py":wrapper(target)
        print(target)
        return
    if target.suffix!=".command":raise ValueError("Use .command, .py, .cmd or .sh")
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("x",encoding="utf-8",newline="\n") as f:
        f.write(head+body+"__FIGURE_STUDIO_9D01__\n")
    target.chmod(0o700)
    print(target)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("projects",nargs="+",type=Path)
    p.add_argument("--bundle",type=Path,help="Create a .command, .py, .cmd or .sh launcher containing editor, local server, and projects, then exit")
    server_options(p)
    args=p.parse_args()
    try:
        files=snapshots(args.projects)
        frame=template()
        if args.bundle:bundle(files,frame,args.bundle)
        else:serve([(n,frame.replace("__STUDIO_PAYLOAD__",v).encode("utf8")) for n,v in files],args)
    except (OSError,ValueError,KeyError) as exc:
        sys.exit(f"无法打开图稿，{exc}")
