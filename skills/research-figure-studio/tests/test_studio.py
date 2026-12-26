"""Round-trip tests for the offline editor. Requires the build-time packages and local fonts."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
ST=ROOT/"studio"
sys.path.insert(0,str(ST))
sys.path.insert(0,str(ROOT/"scripts"))
import drawing
import handoff
from build import BANNER, safe_json, template, unpack_index
from microfigure import Figure


class StudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out=Path(tmp.name)
        cfg=cls.out/"fonts.json"
        cfg.write_text('{"chinese": false}',encoding="utf-8")
        subprocess.run([sys.executable,str(ST/"build.py"),str(ROOT/"assets/selection.scene.json"),
                        "--font-config",str(cfg),"--out",str(cls.out/"first.html"),"--strict-layout","--proof"],
                       capture_output=True,text=True,check=True)
        cls.obj=handoff.read_payload(cls.out/"first.html")
        cls.fonts=cls.obj["resources"]["faces"]

    def setUp(self):
        self.doc=deepcopy(self.obj["doc"])
        self.nodes={n["id"]:n for n in self.doc["nodes"]}

    def render(self):
        return drawing.render_model(self.doc,self.fonts)

    def test_standalone_no_dependencies_and_no_overwrite(self):
        args=[sys.executable,"-I","-S",str(self.out/"first.py"),"--editor","--out",str(self.out/"again")]
        subprocess.run(args,check=True,capture_output=True)
        for ext in ("svg","pdf"):
            self.assertEqual((self.out/("first."+ext)).read_bytes(),(self.out/("again."+ext)).read_bytes())
        self.assertEqual(handoff.read_payload(self.out/"again.html"),self.obj)
        self.assertNotEqual(subprocess.run(args,capture_output=True).returncode,0)
        tree=ET.parse(self.out/"again.svg")
        ids=[e.attrib["id"] for e in tree.iter() if "id" in e.attrib]
        self.assertEqual(len(set(ids)),len(ids))
        self.assertIn("input--r2c3",ids)
        self.assertIn("pool_label--run2",ids)

    def test_moved_cell_and_links(self):
        scene=self.render()
        self.nodes["input"]["parts"]={"r2c5":{"dx":1.5,"fill":"#A6541B"}}
        now=self.render()
        for k in ("row2","row5","to_pool"):
            before=scene["groups"][k]["parts"][0]["pts"][0][0]
            after=now["groups"][k]["parts"][0]["pts"][0][0]
            self.assertAlmostEqual(after-before,1.5 if k=="row2" else 0)
        self.assertEqual(now["groups"]["input"]["partbox"]["r2c4"],scene["groups"]["input"]["partbox"]["r2c4"])

    def test_multiline_text_and_subscript(self):
        self.nodes["pool_label"]["text"]="Mean *z*_{i}\nper row"
        g=self.render()["groups"]["pool_label"]
        self.assertLess(g["partbox"]["run1"][1],g["partbox"]["run3"][1])
        self.assertGreater(g["partbox"]["sub1"][1],g["partbox"]["run2"][1])

    def test_layout_review(self):
        self.assertEqual(drawing.layout_review(self.doc,self.render()),[])
        self.nodes["output_name"].update(parent="input",x=0)
        self.nodes["heading"].update(x=138,y=53,size=5)
        events={r[1] for r in drawing.layout_review(self.doc,self.render())}
        self.assertTrue({"touch","wire","tiny"} <= events)
        self.nodes["heading"]["hidden"]=True
        self.assertNotIn("tiny",{r[1] for r in drawing.layout_review(self.doc,self.render())})

    def test_invalid_reference_or_style(self):
        self.nodes["input"]["parent"]="input_name"
        with self.assertRaises(ValueError):self.render()
        del self.nodes["input"]["parent"]
        self.nodes["row5"]["b"]="subset.left"
        with self.assertRaises(ValueError):self.render()
        self.nodes["row5"]["b"]="subset.w"
        self.nodes["output"]["fill"]="missing_color"
        with self.assertRaises(ValueError):self.render()

    def test_index_retains_explicit_overrides(self):
        f=Figure(200,80,"example",{"base":"#77AADD"},{"body":10})
        f.add("matrix","grid",30,36,w=30,h=24,cols=4,rows=3,fill="base")
        f.add("caption","label",98,36,text="Matrix *M*_{i}")
        f.edit("matrix--r2c1",dx=.6,fill="#FFC123")
        f.edit("caption--sub1",dy=.3)
        f.build()
        scene=unpack_index(f.index(),None)
        n={d["id"]:d for d in scene["nodes"]}
        self.assertEqual(n["matrix"]["parts"]["r2c1"]["dx"],.6)
        self.assertEqual(n["caption"]["parts"]["sub1"]["dy"],.3)

    def test_handoff_and_protected_fields(self):
        first=deepcopy(self.obj)
        first["authorEdits"]={"pool":["x"],"input":["parts.r2c3.fill"],"$document":["colors.selected"]}
        dest=handoff.extract(first,self.out/"transfer")
        self.assertEqual(json.loads(dest.read_text(encoding="utf-8"))["authorEdits"],first["authorEdits"])
        with self.assertRaises(FileExistsError):handoff.extract(first,dest.parent)
        nxt=deepcopy(first)
        self.assertFalse(handoff.preserved(first,nxt))
        nodes={n["id"]:n for n in nxt["doc"]["nodes"]}
        nodes["pool"]["x"]+=4
        nodes["input"]["parts"]={"r2c3":{"fill":"#AD78EA"}}
        nxt["doc"]["colors"]["selected"]="#503010"
        self.assertCountEqual(handoff.preserved(first,nxt),["pool.x","input.parts.r2c3.fill","$document.colors.selected"])

    def test_handoff_pin_is_visual_and_survives_reparent_and_palette_changes(self):
        base=deepcopy(self.obj)
        base["doc"]["journal"]={"pins":{"input":["parts.r1c2.*"]}}
        def alter(fn):
            after=deepcopy(base)
            nodes={n["id"]:n for n in after["doc"]["nodes"]}
            fn(nodes,after["doc"])
            return handoff.preserved(base,after)
        ids=["input.parts.r1c2.*"]
        self.assertEqual(alter(lambda n,d:n["input"].update(x=n["input"]["x"]+1)),ids)
        self.assertEqual(alter(lambda n,d:d["colors"].update(feature="#F7892C")),ids)
        self.assertEqual(alter(lambda n,d:d.pop("journal")),ids)
        self.assertEqual(alter(lambda n,d:n["input"].update(parts={"r1c2":{"fill":"#AA7733"}})),ids)
        self.assertEqual(alter(lambda n,d:n["input"].update(parts={"r1c3":{"fill":"#AA7733"}})),[])
        self.assertEqual(alter(lambda n,d:n["pool"].update(y=34)),[])

    def test_handoff_child_inherited_order_and_manual_fields(self):
        base=deepcopy(self.obj)
        base["doc"]["journal"]={"rounds":[{"what":{"pool_label":["x"]}}]}
        after=deepcopy(base)
        nodes={n["id"]:n for n in after["doc"]["nodes"]}
        nodes["pool"]["x"]+=4
        self.assertEqual(handoff.preserved(base,after),["pool_label.x"])
        after=deepcopy(base)
        next(n for n in after["doc"]["nodes"] if n["id"]=="pool")["y"]+=4
        self.assertEqual(handoff.preserved(base,after),[])
        base["authorEdits"]={"pool_label":["x"],"input":["fill"]}
        after=deepcopy(base)
        after["doc"]["colors"]["feature"]="#FF8899"
        self.assertEqual(handoff.preserved(base,after),["input.fill"])
        after=deepcopy(base);after["doc"]["nodes"]=[n for n in base["doc"]["nodes"] if n["id"]!="pool_label"]
        self.assertEqual(handoff.preserved(base,after),["pool_label.x"])

    def test_data_block_never_executed(self):
        payload={"doc":self.doc,"resources":{"pictures":{},"families":[]}}
        self.nodes["pool_label"]["text"]="A & B </script><b>demo</b>"
        self.assertNotIn("<",safe_json(payload))
        self.assertEqual(template().count(BANNER),1)
        file=self.out/"safe.html"
        file.write_text(template().replace(BANNER,safe_json(payload)),encoding="utf-8")
        self.assertEqual(handoff.read_payload(file),payload)
        with self.assertRaises(ValueError):handoff.read_payload(self.out/"first.svg")


if __name__=="__main__":
    unittest.main()
