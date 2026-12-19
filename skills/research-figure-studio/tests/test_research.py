"""Run locally with python3 -m unittest discover -s tests -v. No network or project edits."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import fitz
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]


class InputTest(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.t=Path(temp.name)

    def tool(self,name,*args,ok=True):
        p=subprocess.run([sys.executable,str(ROOT/"scripts"/(name+".py")),*map(str,args)],cwd=self.t,
                         capture_output=True,text=True)
        self.assertEqual(p.returncode==0,ok,p.stderr+p.stdout)
        return p

    def test_tex_omits_only_target_and_preserves_anchors(self):
        src=self.t/"main.tex"
        src.write_text(r"""\section{Inputs}
\input{part}
\section{Limits}
\cite{method}
\bibliography{local}
""",encoding="utf-8")
        (self.t/"part.tex").write_text(r"""Proof before
\begin{figure*}
\includegraphics{old.pdf}
\caption{OLD LABEL}\label{fig:method}
\end{figure*}
Proof after % \cite{unused}
\begin{figure}\caption{Other result}\label{fig:data}\end{figure}
""",encoding="utf-8")
        (self.t/"local.bib").write_text('@article{method, title={Meaning of {A} and B}}',encoding="utf-8")
        old=src.read_bytes()
        self.tool("read_paper","main.tex","--omit-figure","fig:method","--out","blind")
        plain=(self.t/"blind/manuscript.txt").read_text()
        index=json.loads((self.t/"blind/reading-index.json").read_text())
        self.assertIn("[part.tex:6] Proof after",plain)
        self.assertIn("Other result",plain)
        self.assertNotIn("OLD LABEL",plain)
        self.assertNotIn("old.pdf",plain)
        self.assertEqual(index["citations"],[dict(key="method",count=1,title="Meaning of A and B")])
        self.assertEqual(src.read_bytes(),old)
        self.assertEqual(len(index["sections"]),2)
        self.tool("read_paper","main.tex","--omit-figure","bad","--out","empty",ok=False)
        self.assertFalse((self.t/"empty").exists())

    def test_tex_cycle_and_outside_file(self):
        private=self.t/"private.tex"
        private.write_text("secret")
        sub=self.t/"draft"
        sub.mkdir()
        (sub/"a.tex").write_text(r"Visible \input{a}\input{../private}")
        self.tool("read_paper","draft/a.tex","--out","read")
        self.assertNotIn("secret",(self.t/"read/manuscript.txt").read_text())
        self.assertGreaterEqual(len(json.loads((self.t/"read/reading-index.json").read_text())["warnings"]),2)

    def test_pdf_omission_and_visual_proof(self):
        with fitz.open() as doc:
            p=doc.new_page(width=300,height=250)
            p.insert_text((24,18),"Keep above")
            p.draw_rect((30,45,200,92),fill=(0,0,.7))
            p.insert_text((24,111),"Figure 1. Target drawing")
            p.insert_text((24,161),"Keep below")
            doc.save(str(self.t/"sample.pdf"))
        raw=(self.t/"sample.pdf").read_bytes()
        self.tool("read_paper","sample.pdf","--omit-box","1:10,28,287,126","--blind-pdf","--out","masked")
        text=(self.t/"masked/manuscript.txt").read_text()
        self.assertIn("Keep above",text)
        self.assertIn("Keep below",text)
        self.assertNotIn("Target drawing",text)
        self.assertEqual(raw,(self.t/"sample.pdf").read_bytes())
        with Image.open(self.t/"masked/masked-p1.png") as im:
            self.assertEqual(im.getpixel((140,120)),(255,255,255))
        with fitz.open(self.t/"masked/paper.pdf") as m:
            self.assertEqual(len(m),1)
            self.assertFalse(m[0].get_text().strip())
            self.assertEqual(len(m[0].get_images()),1)
        self.tool("read_paper","sample.pdf","--blind-pdf","--out","unmasked",ok=False)
        self.tool("read_paper","sample.pdf","--omit-box","2:0,0,12,40","--out","bad",ok=False)

    def test_word_paragraphs_and_table(self):
        from docx import Document
        d=Document()
        d.add_heading("Title",1)
        d.add_paragraph("Mechanism")
        d.add_table(rows=1,cols=2).cell(0,0).text="Ablation"
        d.add_paragraph("Limitations")
        d.save(self.t/"tiny.docx")
        self.tool("read_paper","tiny.docx","--out","word")
        s=(self.t/"word/manuscript.txt").read_text()
        self.assertLess(s.index("Mechanism"),s.index("Ablation"))
        self.assertLess(s.index("Ablation"),s.index("Limitations"))

    def test_scout_ranking_and_override(self):
        with fitz.open() as doc:
            p=doc.new_page(width=390,height=320)
            p.insert_text((23,125),"Figure 1. Qualitative performance comparison",fontsize=10)
            p=doc.new_page(width=390,height=320)
            p.draw_rect((35,51,310,120),fill=(0,.5,.5))
            p.insert_text((20,156),"Figure 2. Overview of the proposed pipeline and its branches.",fontsize=10)
            p=doc.new_page(width=390,height=320)
            p.draw_rect((20,20,50,50))
            doc.save(str(self.t/"m.pdf"))
        self.tool("figure_scout",".","--out","scout")
        record=json.loads((self.t/"scout/papers.json").read_text())[0]
        self.assertEqual(record["previews"][0]["figure"],"2")
        self.assertTrue((self.t/"scout/sheet-1.png").is_file())
        file=self.t/"refs.json"
        file.write_text(json.dumps([dict(id="scan",pdf="m.pdf",page=3,box=[10,10,80,80]),
                                    dict(id="bad",pdf="missing.pdf")]))
        self.tool("figure_scout",file,"--out","manual",ok=False)
        results=json.loads((self.t/"manual/papers.json").read_text())
        self.assertEqual(results[0]["previews"][0]["crop"],"explicit")
        self.assertIn("error",results[1])
        self.assertTrue((self.t/"manual/sheet-1.png").is_file())
