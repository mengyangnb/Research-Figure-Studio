#!/usr/bin/env python3
"""Produce a line- or page-addressable manuscript and reading index. Does not run TeX or upload text."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re
import sys


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def plain(s):
    return re.sub(r'\s+', ' ', re.sub(r'[{}$]', '', s)).strip()


def walk_tex(main, omissions, report):
    root = main.parent
    active = []
    found = set()

    def expand(file):
        file = file.resolve()
        if not file.is_relative_to(root) or not file.is_file() or file in active:
            report["warnings"].append("Review unresolved, external or cyclic input: "+file.name)
            return
        active.append(file)
        name = file.relative_to(root).as_posix()
        report["inputs"][name] = digest(file)
        txt = re.sub(r'(?<!\\)%[^\n]*', '', file.read_text(encoding='utf-8-sig'))

        def hide(m):
            for key in omissions:
                if "{"+key+"}" in m[0]:
                    found.add(key)
                    return "[target figure and its caption withheld]"+"\n"*m[0].count("\n")
            return m[0]
        txt = re.sub(r'\\begin\{(figure\*?)\}.*?\\end\{\1\}',hide,txt,flags=re.S)
        for n,line in enumerate(txt.splitlines(),1):
            anchor = f"{name}:{n}"
            parts = re.split(r'\\(?:input|include)\s*\{([^}]+)\}',line)
            for i,part in enumerate(parts):
                if i%2:
                    sub = Path(part.strip())
                    if not sub.suffix:
                        sub = sub.with_suffix('.tex')
                    f = root/sub
                    yield from expand(f if f.is_file() else file.parent/sub)
                elif part.strip():
                    yield anchor,part.strip()
        active.pop()

    yield from expand(main)
    if set(omissions)-found:
        raise ValueError("Could not isolate target figure(s): " + str(set(omissions)-found))
    report["omitted_figures"]=sorted(found)


def records(args,report,proofs):
    p = args.input.resolve()
    typ = p.suffix.lower()
    if getattr(args,"blind_pdf",False) and not args.omit_box:
        raise ValueError("Supply the approved page boxes, including captions, with --omit-box before --blind-pdf")
    if args.omit_box and typ != ".pdf":
        raise ValueError("--omit-box requires a PDF")
    if args.omit_figure and typ != ".tex":
        raise ValueError("--omit-figure is a TeX label or image path including extension; supply a stripped copy for other formats")
    if typ==".tex":
        yield from walk_tex(p,args.omit_figure,report)
    elif typ==".pdf":
        import fitz
        with fitz.open(str(p)) as doc:
            report["pages"]=len(doc)
            boxes={}
            for item in args.omit_box:
                number,coords=item.split(":",1)
                i=int(number)
                if not 1<=i<=len(doc):
                    raise ValueError("Page outside document: "+number)
                rect=fitz.Rect(list(map(float,coords.split(","))))
                if rect.is_empty or not doc[i-1].rect.contains(rect):
                    raise ValueError("Invalid PDF rectangle: "+item)
                boxes.setdefault(i,[]).append(rect)
            report["omitted_boxes"]=args.omit_box
            blind=fitz.open() if getattr(args,"blind_pdf",False) else None
            for i,page in enumerate(doc,1):
                if i in boxes:
                    for rect in boxes[i]:
                        page.add_redact_annot(rect*page.derotation_matrix,fill=(1,1,1))
                    page.apply_redactions(images=2,graphics=2,text=0)
                    for rect in boxes[i]:
                        page.draw_rect(rect*page.derotation_matrix,fill=(1,1,1),color=None)
                    proofs[f"masked-p{i}.png"]=page.get_pixmap(dpi=144,annots=False).tobytes("png")
                if blind is not None:
                    if i in boxes:
                        target=blind.new_page(width=page.rect.width,height=page.rect.height)
                        target.insert_image(target.rect,stream=proofs[f"masked-p{i}.png"])
                        for area in boxes[i]:
                            if min(area.width,area.height)>4:
                                probe=target.get_pixmap(clip=area+(1.5,1.5,-1.5,-1.5),colorspace=fitz.csGRAY)
                                if min(probe.samples)<250:
                                    raise ValueError(f"Non-blank masked region on page {i}. Check coordinates.")
                    else:
                        blind.insert_pdf(doc,from_page=i-1,to_page=i-1,links=False,annots=False,widgets=False)
                s=page.get_text("text").strip()
                if len(s)<100 or s.count("\ufffd")>max(1,len(s)*.02):
                    report["warnings"].append(f"Inspect or OCR page {i}")
                yield f"p.{i}",s or "[no extracted text]"
            if blind is not None:
                proofs["paper.pdf"]=blind.tobytes(garbage=4,deflate=True,clean=True)
                blind.close()
                report["warnings"].append("Masked pages are visual only. Pair paper.pdf with manuscript.txt. Check all hidden areas and captions before handoff.")
            report["sections"]=[{"where":f"p.{k}","title":v} for _,v,k in doc.get_toc()]
        report["warnings"].append("Check multi-column order, math, figures, tables and footnotes against rendered pages")
    elif typ==".docx":
        from docx import Document
        from docx.table import Table
        from docx.text.paragraph import Paragraph
        doc=Document(p)
        for i,x in enumerate(doc.element.body.iterchildren(),1):
            tag=x.tag.split("}")[-1]
            if tag=="p":
                para=Paragraph(x,doc)
                if para.text.strip():
                    yield f"block.{i}",para.text
                    if para.style and para.style.name.startswith('Heading'):
                        report["sections"].append(dict(where=f"block.{i}",title=para.text))
            elif tag=="tbl":
                for j,row in enumerate(Table(x,doc).rows,1):
                    yield f"block.{i}.row.{j}",' | '.join(c.text for c in row.cells)
        report["warnings"].append("Check Word equations, text boxes, tracked edits and footnotes separately")
    elif typ in (".md",".txt",".markdown"):
        for i,s in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
            if s.strip():
                yield f"L{i}",s
    else:
        raise ValueError("Supported inputs: .pdf .tex .docx .txt .md")


def bib_titles(text):
    entries=re.split(r'(?mi)^\s*@\w+\s*[{(]\s*([^,\s]+)\s*,',text)
    for key,body in zip(entries[1::2],entries[2::2]):
        m=re.search(r'(?i)\btitle\s*=\s*([{"])',body)
        if not m:
            continue
        depth=1
        for pos in range(m.end(),len(body)):
            ch=body[pos]
            if body[pos-1]=="\\":
                continue
            if m[1]=='"':
                if ch=='"':
                    depth=0
            else:
                depth += int(ch=='{')-int(ch=='}')
            if depth==0:
                yield key,plain(body[m.end():pos])
                break


def run(a):
    p=a.input.resolve()
    index=dict(source=p.name,inputs={p.name:digest(p)},sections=[],captions=[],warnings=[])
    lines,keys,bibs=[],Counter(),set(a.bib)
    proofs={}
    for loc,s in records(a,index,proofs):
        lines.append(f"[{loc}] {s}\n")
        for h,tag in ((r'\\(?:title|(?:sub)*section|chapter)\*?\{(.+?)\}\s*$|^#{1,6}\s+(.+)$','sections'),
                      (r'\\caption(?:\[[^]]*\])?\{(.+)\}\s*$','captions')):
            m=re.search(h,s)
            if m:
                index[tag].append({"where":loc,"title":plain(next(x for x in m.groups() if x))})
        for m in re.findall(r'\\(?:[cC]ite\w*|autocite|parencite)\*?(?:\[[^]]*\])*\{([^}]+)\}',s):
            keys.update(k.strip() for k in m.split(','))
        if p.suffix.lower()==".tex":
            for m in re.findall(r'\\(?:bibliography|addbibresource)\{([^}]+)\}',s):
                for item in m.split(','):
                    b=(p.parent/item.strip()).with_suffix('.bib').resolve()
                    if b.is_relative_to(p.parent):
                        bibs.add(b)
                    else:
                        index["warnings"].append("Supply --bib explicitly for external file "+b.name)
    refs={}
    for bib in sorted(bibs):
        if not bib.is_file():
            index['warnings'].append('Missing bibliography '+bib.name)
            continue
        index['inputs'][bib.name]=digest(bib)
        refs.update(bib_titles(bib.read_text(encoding="utf-8-sig")))
    index["citations"]=[dict(key=k,count=n,title=refs.get(k)) for k,n in keys.most_common()]
    if not lines:
        raise ValueError("No text found")
    index["blocks"]=len(lines)
    a.out.mkdir(parents=True,exist_ok=False)
    for filename,raw in proofs.items():
        (a.out/filename).write_bytes(raw)
    (a.out/'manuscript.txt').write_text(''.join(lines),encoding="utf-8")
    (a.out/'reading-index.json').write_text(json.dumps(index,indent=2,ensure_ascii=False)+'\n',encoding="utf-8")
    print(f"{len(lines)} blocks · {len(index['sections'])} headings · {len(keys)} citation keys · {len(index['warnings'])} warnings")
    for msg in index["warnings"]:
        print("Review:",msg)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("--bib",type=Path,action="append",default=[])
    p.add_argument("--omit-figure",action="append",default=[],help="Exact TeX label or graphic path within a figure environment")
    p.add_argument("--blind-pdf",action="store_true",help="Also create a visual PDF with masked pages flattened. Use the text sidecar for those pages.")
    p.add_argument("--omit-box",action="append",default=[],help="PDF page:x0,y0,x1,y1 in displayed page points; repeatable")
    p.add_argument("--out",type=Path,required=True,help="New private directory")
    try:
        run(p.parse_args())
    except Exception as err:
        print(f"{type(err).__name__}: {err}",file=sys.stderr)
        sys.exit(2)
