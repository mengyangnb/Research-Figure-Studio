"""Local, synthetic examples only. No real manuscript or model access."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import fitz

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"studio"))
sys.path.insert(0,str(ROOT/"scripts"))
from paper import validate_overview, manuscript
import figure_review as review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.src=self.root/"input.json"
        self.out=self.root/"proof"
        with fitz.open() as d:
            front=d.new_page(width=200,height=200)
            front.insert_text((10,100),"NOT IN THE REVIEW")
            p=d.new_page(width=200,height=200)
            red=fitz.Pixmap(fitz.csRGB,5,5,b"\xff\0\0"*25,False).tobytes("png")
            blue=fitz.Pixmap(fitz.csRGB,5,5,b"\0\0\xff"*25,False).tobytes("png")
            for x,src in [(20,red),(60,red),(100,blue)]:
                p.insert_image((x,40,x+20,60),stream=src)
            p.insert_image((160,140,180,160),stream=blue)
            p.insert_text((12,120),"Fig. 1. Cross-view prediction.",fontsize=9)
            p.insert_text((15,178),"OUTSIDE",fontsize=10)
            for angle in [0,90]:
                p.set_rotation(angle)
                d.save(str(self.root/f"s{angle}.pdf"))
        self.item=dict(pdf="s0.pdf",label="Original",page=2,box=[10,20,150,90],
                       caption_box=[10,100,165,130])

    def compose(self,items):
        self.src.write_text(json.dumps(items),encoding="utf-8")
        return review.run(self.src,self.out,width_mm=140,thumb=320)

    def test_equal_width_crop_and_caption(self):
        fields=dict(self.item,pdf="s90.pdf",box=[110,10,180,150],
                    caption_box=[70,10,100,165],label="Rotated")
        report=self.compose([self.item,fields])
        first,second=report["figures"]
        self.assertEqual((first["height_mm"],second["height_mm"]),(70,280))
        for row in report["figures"]:
            self.assertEqual(row["images"],3)
            self.assertEqual(row["distinct_rasters"],2)
            self.assertEqual([x['uses'] for x in row['assets']],[2,1])
            self.assertEqual(row["caption"]["text"],"Cross-view prediction.")
            self.assertEqual(row["caption"]["words"],2)
            self.assertEqual(len(row["repeated"]),1)
        self.assertAlmostEqual(first["assets"][0]["placements"][0]["ppi"],5*25.4/20,delta=.051)
        self.assertEqual(second["assets"][0]["placements"][0]["box"],[140,20,160,40])
        self.assertEqual(json.loads((self.out/"review.json").read_text()),report)
        for name in ["thumbnail.png","gray.png"]:
            self.assertGreater((self.out/name).stat().st_size,100)
        with fitz.open(self.out/"compare.pdf") as pdf:
            self.assertEqual(len(pdf),1)
            self.assertEqual(len(pdf[0].get_image_info()),2)
            self.assertNotIn("OUTSIDE",pdf[0].get_text())
            self.assertNotIn("Cross-view prediction",pdf[0].get_text())
            self.assertNotIn("NOT IN",pdf[0].get_text())
        with fitz.open(self.out/"captions.pdf") as pdf:
            self.assertEqual(len(pdf),2)
            self.assertIn("Cross-view prediction.",pdf[0].get_text())
            self.assertEqual(first["caption"]["proof_lines"],1)
            self.assertEqual(second["caption"]["proof_page"],2)
            self.assertNotIn("OUTSIDE",pdf[1].get_text())
        with fitz.open(self.out/"reuse.pdf") as pdf:
            self.assertEqual(len(pdf),2)
            self.assertIn("#1    2 uses",pdf[0].get_text())
            self.assertNotIn("OUTSIDE",pdf[0].get_text())
            self.assertEqual(len(pdf[0].get_image_info()),1)
        with self.assertRaises(FileExistsError):
            self.compose([self.item])

    def test_bilingual_caption_separate_from_blind_board(self):
        raw={k:v for k,v in self.item.items() if k!="caption_box"}
        report=self.compose([raw,dict(raw,caption="采样与统计。\nTime t. "+("Measured RGB. "*17))])
        self.assertNotIn("caption",report["figures"][0])
        caption=report["figures"][1]["caption"]
        self.assertGreater(caption["proof_lines"],1)
        self.assertEqual(caption["han"],5)
        with fitz.open(self.out/"captions.pdf") as pdf:
            self.assertEqual(len(pdf),1)
            self.assertIn("采样与统计",pdf[0].get_text())
            self.assertEqual(pdf[0].get_text().count("Measured"),17)

    def test_unconfirmed_areas_and_conflicting_captions(self):
        for override in [dict(page=0),dict(page=3),dict(page=True),dict(box=None),
                         dict(box=[0,0,300,5]),dict(box=[10,10,20,float("nan")]),
                         dict(caption_box=[100,80,150,110]),dict(caption="conflict"),
                         dict(caption=1),dict(pdf=12)]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                self.compose([dict(self.item,**override)])
            self.assertFalse(self.out.exists())
        with self.assertRaises(ValueError):
            self.compose([{"pdf":"s0.pdf","label":"Need page and crop"}])

    def test_bindings(self):
        doc=json.loads((ROOT/"assets/selection.scene.json").read_text())
        doc["overview"]={"outputs":["output_name"],"headings":["heading"],
                         "families":[{"name":"Views","ids":["input","subset"]}],"axis":"x"}
        validate_overview(doc)
        for key,value in [("outputs",["missing"]),("headings",["pool"]),("caption",[]),
                          ("axis","XY"),("keep","input"),("singleAxis",True),
                          ("families",[dict(name="test",ids=["input","input"])])]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                validate_overview(dict(doc,overview={key:value}))
        validate_overview(dict(doc,overview={"keep":["deleted"]}),strict=False)
        f=self.root/"paper.txt"
        f.write_text("Pool the selected entries.",encoding="utf-8")
        r=dict(name="Link",ids=["to_output"],evidence="Pool",edge=["pool","output"],directed=True)
        self.assertTrue(manuscript(doc,f,[r])["checks"][0]["directed"])
        for invalid in [dict(directed="yes"),dict(edge=["pool"]),dict(ids=["input"]),dict(edge=["pool","missing"])]:
            with self.assertRaises(ValueError):
                manuscript(doc,f,[dict(r,**invalid)])


if __name__=="__main__":
    unittest.main()
