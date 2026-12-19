"""The template compiler never needs the private deck to run these tests."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import unittest, sys,json,math
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/"studio"),str(P/"scripts")]
from materials import search,place,catalogue,palettes,DB,pages,ITEMS
from illustrate import site_marker,site_cell
from extract_shapes import read,inventory
import drawing

class TestMaterials(unittest.TestCase):
    def test_reference_coverage(self):
        self.assertEqual(len(DB["groups"]),17)
        self.assertEqual(len(ITEMS),47)
        self.assertEqual([p['page']for p in pages()],list(range(1,54)))
        self.assertTrue(all(p["keys"]for p in pages()[:-1]))
        self.assertEqual([t["key"]for t in search("swin")],["windows"])
        self.assertEqual([t["key"]for t in search("52 4x4")],["tiles"])
        self.assertTrue(all(t["source"]for t in search("52")))
        self.assertEqual(pages("QDMN")[0]['keys'],['bank'])
        self.assertEqual([len(p['colors'])for p in palettes()],[5]*6+[9,7])
        self.assertEqual(len({v for p in palettes()for v in p['colors']}),45)
        self.assertEqual(palettes()[3]["colors"][0],"#3A5D71")
        with TemporaryDirectory() as dr:
            folder=Path(dr)/"预览";folder.mkdir()
            (folder/'02.png').touch()
            self.assertEqual(pages("2",dr)[0]['preview'],str((folder/'02.png').resolve()))
            self.assertNotIn("preview",pages("3",dr)[0])

    def test_every_mark_draws(self):
        for spec in catalogue()['items']:
            with self.subTest(spec["key"]):
                n=place(spec['key'],'panel',120,60,width=spec['node']['w'],accent="#FF0044")
                doc=dict(title=spec["key"],width=240,height=120,colors={},sizes={},font="f0",nodes=[n])
                scene=drawing.render_model(doc,{})
                g=scene["groups"]["panel"]
                self.assertEqual(len(g["parts"]),len(n["marks"]))
                self.assertEqual(len(g["partbox"]),len(n["marks"]))
                self.assertFalse(drawing.layout_review(doc,scene))
                x0,y0,x1,y1=g['box']
                self.assertTrue(120-n['w']/2-1<=x0<=x1<=120+n['w']/2+1,(spec['key'],g['box']))
                self.assertTrue(60-n['h']/2-1<=y0<=y1<=60+n['h']/2+1,(spec['key'],g['box']))
                svg=drawing.as_svg(doc,scene,{},{});pdf=drawing.as_pdf(doc,scene,{},{})
                self.assertNotIn("<image",svg)
                self.assertNotIn("/Subtype /Image",pdf)
                self.assertIn("panel--"+n['marks'][0]['id'],svg)
                json.dumps(n,allow_nan=False)

    def test_personal_copy(self):
        a=place("funnel","left",50,50,fill="#5544BB")
        b=place("funnel","right",150,50,width=a["w"]*2)
        a["marks"][0]["fill"]="#BB2222"
        self.assertEqual(len(b["marks"]),15)
        self.assertNotEqual(a["marks"][0],b["marks"][0])
        self.assertEqual([a["sourceShape"],a["materialPages"]],[33,[52]])
        self.assertAlmostEqual(a["h"]*2,b["h"])
        for v in [0,-.1,float("nan"),float("inf")]:
            with self.assertRaises(ValueError):place("field","id",60,60,width=v)
        with self.assertRaises(ValueError):place("field","a--s",60,60)

    def test_cell_and_marker(self):
        self.assertEqual(site_cell(0,0,4,5),(1,1))
        self.assertEqual(site_cell(.4,.25,4,5),(2,3))
        self.assertEqual(site_cell(1,1,4,5),(4,5))
        self.assertEqual(site_cell((1+.5)/5,(3+.5)/4,4,5),(4,2))
        pic=dict(id="source",kind="image",w=160,h=90)
        n=site_marker("a",pic,.25,.75)
        self.assertEqual((n["x"],n["y"],n["parent"]),(-40,22.5,"source"))
        for u in [1.0001,-.1,float("nan")]:
            with self.assertRaises(ValueError):site_marker("a",pic,u,0)
        with self.assertRaises(ValueError):site_cell(0,0,3.5,3)

    def test_archive_is_metadata_only(self):
        with TemporaryDirectory()as temp:
            f=Path(temp)/"mini.pptx"
            with ZipFile(f,'w')as z:
                z.writestr("ppt/slides/slide8.xml",'<s><spTree><grpSp><nv><cNvPr id="7"/></nv><sp><prstGeom prst="rect"/><t>anything</t></sp></grpSp></spTree></s>')
                z.writestr("bad.xml",'<!DOCTYPE foo [<!ENTITY ext SYSTEM "file:///absent">]><foo/>')
            with ZipFile(f)as z:
                self.assertEqual(list(inventory(z)),[dict(part=8,group=7,kinds=['rect'],shapes=1,text=True,media=0,frames=0)])
                with self.assertRaises(ValueError):read(z,"bad.xml")

if __name__=='__main__':unittest.main()
