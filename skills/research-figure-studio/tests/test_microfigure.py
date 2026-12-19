"""Round trips, local changes and failure boundaries for the Python microelement workflow."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import Image, ImageChops

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from design_to_python import generate
from element_check import details, changes, scope
from microfigure import Figure
from locator import build as locate


def figure():
    f=Figure(260,100,"Simple",{"signal":"#287B62","active":"#E29439","shade":"#CBD6DE"},{"body":9})
    f.add("features","grid",38,52,w=42,h=50,rows=6,cols=5,fill="signal",shadow="shade",
          highlight="active",selected=[2,5])
    f.add("name","label",0,35,text="*k* samples *F*_{i}",parent="features")
    f.add("box","rect",147,52,w=60,h=25,fill="active")
    f.add("verb","label",0,0,parent="box",text="Mean *z*_{i}",bold=True)
    f.link("flow","features.e","box.w",route="x")
    return f


def render(f):
    f.build()
    return f.index()


class MicroTest(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.t=Path(temp.name)

    def test_composite_moves_and_two_axis_alignment(self):
        a=figure()
        base=render(a)
        a.move("box",dx=8,dy=-5)
        now=render(a)
        self.assertEqual(now["objects"]["verb"]["center"],(155,47))
        self.assertEqual(details(now)["flow--line"]["pts"][-1],(123.8,47))
        self.assertEqual(scope(changes(base,now),["box","verb","flow"]),([],[]))
        a.align("name","features","x").move("features",dx=2)
        self.assertEqual(a.center("name"),(40,87))

    def test_subscript_italic_and_space_metrics(self):
        f=figure()
        d=details(render(f))
        self.assertEqual(d["name--run2"]["text"],"samples")
        self.assertTrue(d["name--run1"]["italic"])
        self.assertFalse(d["name--run2"]["italic"])
        self.assertGreater(d["name--run2"]["bounds"][0]-d["name--run1"]["bounds"][2],1.5)
        self.assertTrue(d["name--sub1"]["italic"])
        self.assertGreater(d["name--sub1"]["y"],d["name--run3"]["y"])
        before=render(f)
        after=render(f.edit("name--sub1",dy=.2,color="active"))
        self.assertEqual(changes(before,after),["name--sub1"])

    def test_one_cell_and_changed_pixels(self):
        f=figure()
        f.save(self.t/"a",dpi=216)
        before=f.index()
        f.edit("features--r2c3",fill="#A3472B")
        f.save(self.t/"b",dpi=216)
        after=f.index()
        self.assertEqual(changes(before,after),["features--r2c3"])
        with Image.open(self.t/"a.png") as a,Image.open(self.t/"b.png") as b:
            l,t,r,h=ImageChops.difference(a,b).getbbox()
            self.assertTrue(98<=l<r<=130 and 101<=t<h<=130)
        self.assertEqual(scope(changes(before,after),["wrong"]),(["features--r2c3"],["wrong"]))
        self.assertEqual(scope(changes(before,before),["features"]),([],["features"]))
        with self.assertRaises(FileExistsError):
            f.save(self.t/"a")

    def test_theme_change_is_role_scoped(self):
        f=figure()
        before=render(f)
        f.colors["signal"]="#9FADBC"
        after=render(f)
        delta=changes(before,after)
        self.assertEqual(len(delta),20)
        self.assertTrue(all(k.startswith("features--r") for k in delta))

    def test_link_to_cell_and_dynamic_elbows(self):
        f=figure()
        f.add("other","dot",232,15,w=6,h=6,fill="active")
        f.link("tip","features--r1c5.e","other.w",gap=[0,2],route="vh",b_offset=(0,.5))
        data=details(render(f))
        line=data["tip--line"]["pts"]
        self.assertEqual(line[0][0],data["features--r1c5"]["bounds"][2])
        self.assertEqual(line[1][0],line[0][0])
        self.assertEqual(line[2],(227,15.5))
        next_line=details(render(f.move("features--r1c5",dx=1)))["tip--line"]["pts"]
        self.assertEqual(next_line[0][0],line[0][0]+1)

    def test_bad_inputs_are_rejected(self):
        cases=[
            lambda f:f.add("box","label",0,0,text="Duplicate"),
            lambda f:f.edit("box",fill="no such color"),
            lambda f:f.edit("features",selected=[0]),
            lambda f:f.edit("features--r1c0",fill="active"),
            lambda f:f.edit("name",font_size=5),
            lambda f:f.edit("name",max_w=2),
            lambda f:f.edit("name",text=""),
            lambda f:f.edit("name",text=chr(0x10FFFF)),
            lambda f:f.edit("name",parent="name"),
            lambda f:f.move("box",dy=91),
            lambda f:f.move("verb",dx=-60),
            lambda f:f.add("copy","label",38,87,text="collision"),
            lambda f:f.align("name","features").align("features","name"),
            lambda f:f.link("bad","box.e","features--r1c8.w"),
            lambda f:f.link("bad","box.e","features.w",via=[(50,50)],route="x")]
        for i,fn in enumerate(cases):
            with self.subTest(case=i), self.assertRaises(ValueError):
                f=figure()
                fn(f)
                f.build()

    def test_image_aspect_provenance_and_copy(self):
        im=self.t/"photo.png"
        Image.new("RGB",(30,20),"navy").save(im)
        f=figure()
        f.root=self.t
        f.add("real","image",214,54,w=30,h=20,file=im.name,source="Controlled test")
        d=render(f)
        self.assertEqual(len(details(d)["real--pixels"]["sha256"]),64)
        with self.assertRaises(ValueError):
            f.edit("real",w=31).build()
        with self.assertRaises(ValueError):
            f.edit("real",w=30,source="").build()
        with self.assertRaises(ValueError):
            f.edit("real",file="../other.png",source="Sample").build()

    def test_anchoring_order_is_independent_of_declaration(self):
        f=figure()
        f.add("small","label",0,0,parent="later",text="Test")
        f.add("later","encoder",223,36,w=38,h=25,fill="signal",flip=True)
        self.assertEqual(render(f)["objects"]["small"]["center"],(223,36))

    def test_portable_compilation_no_draft_or_external_source(self):
        project=self.t/"standalone"
        plan=self.t/"plan.json"
        draft=self.t/"draft.png"
        shutil.copyfile(ROOT/"assets/select-plan.json",plan)
        shutil.copyfile(ROOT/"assets/select-draft.png",draft)
        generate(plan,draft,project)
        plan.unlink()
        draft.unlink()
        dest=self.t/"new folder"/"move"
        dest.parent.mkdir()
        shutil.move(str(project),str(dest))
        env={**os.environ,"PYTHONPATH":"","PYTHONDONTWRITEBYTECODE":"1"}
        args=[sys.executable,str(dest/"draw.py"),"--out","proof/a","--dpi","216","--pptx","--inspect"]
        p=subprocess.run(args,cwd=self.t,env=env,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        base=self.t/"proof"
        self.assertTrue(all((base/("a."+ext)).exists() for ext in ("svg","pdf","png","pptx","inspect.html","elements.json")))
        xml=ET.parse(base/"a.svg").getroot()
        ids=[n.attrib["id"] for n in xml.iter() if "id" in n.attrib]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertIn("features--r2c3",ids)
        self.assertFalse(any(n.tag.endswith("image") for n in xml.iter()))
        data=json.loads((base/"a.elements.json").read_text())
        for g,spec in data["objects"].items():
            script,line=spec["source"].rsplit(":",1)
            self.assertIn(repr(g),(dest/script).read_text().splitlines()[int(line)-1])
        with ZipFile(base/"a.pptx") as z:
            tree=ET.fromstring(z.read("ppt/slides/slide1.xml"))
            self.assertGreaterEqual(len(tree.findall(".//{*}cxnSp")),2)
            self.assertIn("features--r2c3",[x.get("name") for x in tree.iter()])
            self.assertFalse(any(n.startswith("ppt/media/") for n in z.namelist()))

    def test_wrong_draft_cannot_compile(self):
        plan=json.loads((ROOT/"assets/select-plan.json").read_text())
        file=self.t/"plan.json"
        im=self.t/"draft.png"
        shutil.copyfile(ROOT/"assets/select-draft.png",im)
        for update in [{"draft_sha256":"0"*64},{"canvas_px":[100,100]},{"nodes":[dict(id="a",kind="image",
                      at=[100,100],w=20,h=20,file="draft.png",source="draft")]}]:
            file.write_text(json.dumps({**plan,**update}))
            with self.assertRaises(ValueError):
                generate(file,im,self.t/"bad")
            self.assertFalse((self.t/"bad").exists())

    def test_locator_rejects_mismatched_preview(self):
        f=figure()
        f.title="</script><i>Title</i>"
        f.save(self.t/"plot",dpi=144)
        idx=self.t/"plot.elements.json"
        locate(idx,self.t/"one.html","name--sub1")
        self.assertNotIn(f.title,(self.t/"one.html").read_text())
        with self.assertRaises(ValueError):
            locate(idx,self.t/"undefined.html","missing")
        (self.t/"plot.png").write_bytes(b"changed preview")
        with self.assertRaises(ValueError):
            locate(idx,self.t/"stale.html")
