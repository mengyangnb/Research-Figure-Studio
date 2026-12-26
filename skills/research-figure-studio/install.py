#!/usr/bin/env python3
"""Install only this skill into a selected Agent Skills directory. Python 3.9+, no network."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import shutil
import tempfile

SOURCE = Path(__file__).resolve().parent
SLUG = "research-figure-studio"
# User / project conventions. WorkBuddy also supports importing the skill ZIP in its UI.
DEST = {
    "claude-code": (".claude/skills", ".claude/skills"),
    "workbuddy": (".workbuddy/skills", None),
    "codex": (".agents/skills", ".agents/skills"),
    "cursor": (".cursor/skills", ".cursor/skills"),
    "gemini": (".gemini/skills", ".gemini/skills"),
    "copilot": (".copilot/skills", ".github/skills"),
    "opencode": (".config/opencode/skills", ".opencode/skills"),
    "agents": (".agents/skills", ".agents/skills"),
}
LABELS = ("Claude Code", "WorkBuddy", "Codex", "Cursor", "Gemini CLI",
          "GitHub Copilot", "OpenCode", "Agent Skills")
FILES = ("SKILL.md", "requirements.txt", "install.py", "Install-Windows.cmd",
         "agents", "assets", "references", "scripts", "studio", "tests")

def destination(agent, project=None):
    base = project.resolve() if project else Path.home()
    if not base.is_dir():
        raise ValueError("Project directory does not exist")
    folder = DEST[agent][int(project is not None)]
    if not folder:
        raise ValueError("Use WorkBuddy's user installation or import the ZIP in Skills")
    target = base / folder / SLUG
    if not project and agent=="codex":
        legacy = Path(os.environ.get("CODEX_HOME",base/".codex"))/"skills"/SLUG
        if (legacy/"SKILL.md").is_file() and not target.exists():
            return legacy
    return target

def install(target):
    if target.is_symlink():
        raise ValueError("Refusing to replace a symlink")
    if target.resolve()==SOURCE:
        print("Already installed:",target)
        return
    if SOURCE in target.resolve().parents or target.resolve() in SOURCE.parents:
        raise ValueError("Run this installer from an extracted copy outside the destination")
    if target.exists() and not (target/"SKILL.md").is_file():
        raise ValueError("Destination contains unrelated files")
    target.parent.mkdir(parents=True,exist_ok=True)
    backup=None
    with tempfile.TemporaryDirectory(dir=target.parent,prefix=".rfs-install-") as tmp:
        staging=Path(tmp)/SLUG
        staging.mkdir()
        for name in FILES:
            p=SOURCE/name
            if p.is_symlink() or (p.is_dir() and any(k.is_symlink() for k in p.rglob("*"))):
                raise ValueError("Use an unmodified, extracted skill archive")
            if p.is_dir():
                shutil.copytree(p,staging/name,ignore=shutil.ignore_patterns("__pycache__","*.pyc",".DS_Store"))
            else:
                shutil.copy2(p,staging/name)
        if target.exists():
            backup=target.parent.parent/"rfs-backups"/(SLUG+"-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
            backup.parent.mkdir(parents=True,exist_ok=True)
            target.rename(backup)
        try:
            staging.rename(target)
        except OSError:
            if backup:backup.rename(target)
            raise
    if backup:print("Backup:",backup)
    print("Installed:",target)
    print("Restart the agent. For new figures use Python with the packages in requirements.txt.")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent",choices=list(DEST)+["claude"])
    parser.add_argument("--project",type=Path,help="Existing project root instead of your home directory")
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args()
    if not args.agent:
        for pos,label in enumerate(LABELS,1):print(f"{pos}. {label}")
        choice=input("Choose one / 选择工具编号: ").strip()
        if choice not in map(str,range(1,len(DEST)+1)):parser.error("Choose 1-8")
        args.agent=list(DEST)[int(choice)-1]
    try:
        path=destination("claude-code" if args.agent=="claude" else args.agent,args.project)
        if args.dry_run:print(path)
        else:install(path)
    except (OSError,ValueError) as exc:
        parser.exit(1,str(exc)+"\n")
