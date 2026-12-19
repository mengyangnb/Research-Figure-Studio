#!/usr/bin/env python3
"""Render a local PPTX in a temporary LibreOffice profile, with optional fontconfig directories."""
import argparse
from pathlib import Path
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET


def render(args):
    import fitz
    ppt = args.file.resolve()
    renderer = shutil.which(args.renderer)
    if not renderer:
        raise FileNotFoundError("Use --renderer with path to a working LibreOffice soffice")
    if not ppt.is_file() or ppt.suffix.lower() != ".pptx":
        raise ValueError("Expected a local .pptx file")
    if args.out.exists() or args.out.is_symlink():
        raise FileExistsError("Supply a new proof directory")
    if not 36<=args.dpi<=600:
        raise ValueError("Choose a review DPI of 36..600")
    with TemporaryDirectory() as wd:
        temp = Path(wd).resolve()
        env = os.environ.copy()
        if args.font_dir:
            config = ET.Element("fontconfig")
            for folder in args.font_dir:
                if not folder.is_dir():
                    raise NotADirectoryError(folder)
                ET.SubElement(config,"dir").text = str(folder.resolve())
            cache = temp/"cache"
            cache.mkdir()
            ET.SubElement(config,"cachedir").text = str(cache)
            ET.ElementTree(config).write(temp/"fonts.conf",encoding="UTF-8",xml_declaration=True)
            env.update(FONTCONFIG_FILE=str(temp/"fonts.conf"), FONTCONFIG_PATH=str(temp))
        command = [renderer,"-env:UserInstallation="+(temp/"profile").as_uri(),
                   "--headless","--convert-to","pdf","--outdir",str(temp),str(ppt)]
        result = subprocess.run(command,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                text=True,timeout=150,cwd=temp)
        pdf = temp/(ppt.stem+".pdf")
        if result.returncode or not pdf.is_file():
            raise RuntimeError("LibreOffice did not return a PDF: " + result.stdout[-1600:])
        with fitz.open(str(pdf)) as doc:
            if not 1<=args.page<=len(doc):
                raise ValueError("No such page")
            page = doc[args.page-1]
            page.get_pixmap(dpi=args.dpi,alpha=False).save(str(temp/"proof.png"))
            fonts = sorted(set(s["font"] for s in page.get_texttrace()))
        args.out.mkdir(parents=True)
        shutil.copyfile(pdf,args.out/"proof.pdf")
        shutil.copyfile(temp/"proof.png",args.out/"proof.png")
        print("Rendered slide",args.page,"of",ppt.name,"in",args.out)
        print("Rendered fonts:",", ".join(fonts) or "(no text)")
        print("Review proof.png and check proof.pdf with figure_audit.py --strict-glyphs")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    parser.add_argument("--out",type=Path,required=True,help="New proof directory")
    parser.add_argument("--renderer",default="soffice")
    parser.add_argument("--font-dir",type=Path,action="append",help="Repeat for each directory to include")
    parser.add_argument("--page",type=int,default=1)
    parser.add_argument("--dpi",type=int,default=180)
    try:
        render(parser.parse_args())
    except Exception as e:
        print("%s: %s"%(type(e).__name__,e),file=sys.stderr)
        sys.exit(2)
