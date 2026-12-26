"""Functional checks of the new visual tools. No external materials or services."""
from pathlib import Path
import sys
import tempfile
import unittest
import json
import fitz

root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/"studio"),str(root/"scripts"),str(root/"assets")]
import drawing
import illustrate as art
import paper_assets
import visual_proof
from illustrations import binning,alignment


class NativeArt(unittest.TestCase):
    def model(self,*nodes):
        return drawing.render_model(dict(nodes=list(nodes),width=240,height=130,colors={}),{})

    def test_cell_ports_and_local_override(self):
        slab=art.slab("source",38,50,41,43,rows=4,cols=3,slant=7,depth=(5,6),accent=[(2,3)],holes=[(1,1)])
        dest=art.slab("dest",160,50,31,43,rows=3,cols=2)
        link=dict(kind="link",id="wire",a="source--r2c3.e",b="dest--r3c1.w")
        scene=self.model(slab,dest,link)
        self.assertFalse(scene["notices"])
        self.assertNotIn("r1c1",scene["groups"]["source"]["partbox"])
        start=scene["groups"]["wire"]["parts"][0]["pts"][0]
        slab["parts"]={"r2c3":dict(fill="#AB3289",dx=4,dy=-1)}
        second=self.model(slab,dest,link)["groups"]
        self.assertEqual([start[0]+4,start[1]-1],second["wire"]["parts"][0]["pts"][0])
        changed=next(x for x in second["source"]["parts"] if x["part"]=="r2c3")
        self.assertEqual(changed["fill"],"#AB3289")
        self.assertEqual(scene["groups"]["source"]["partbox"]["r3c1"],second["source"]["partbox"]["r3c1"])
        with self.assertRaises(ValueError):art.slab("f",0,0,50,50,accent=[(7,1)])
        with self.assertRaises(ValueError):art.slab("f",0,0,20,20,slant=50)

    def test_projection_identity(self):
        xyz=art.component(32)
        sub=[2,31,215]
        f=art.cloud("full",80,60,92,76,xyz,accent=sub)
        p=art.cloud("part",80,60,92,76,xyz,visible=sub,accent=sub)
        m=self.model(f,p)["groups"]
        for i in sub:
            self.assertEqual(m["full"]["partbox"]["p"+str(i)],m["part"]["partbox"]["p"+str(i)])
        self.assertEqual(len(p["marks"]),len(sub))
        self.assertEqual(art.ortho([(1,0,0),(0,1,1)],0,0),[(1.,0.,0.),(0.,-1.,1.)])
        with self.assertRaises(ValueError):art.cloud("empty",80,60,92,76,xyz,visible=[])
        with self.assertRaises(ValueError):art.cloud("oops",80,60,92,76,xyz,visible=[len(xyz)])

    def test_colours_geometry_and_ids(self):
        self.assertEqual(drawing.mix("#00AAFC",.5),"#80D5FE")
        self.assertEqual(drawing.mix("#00AAFC",-.5),"#00557E")
        p=art.Art("art",50,50,54,40)
        p.curve("arc",(0,2),(2,4),(12,5),(54,38)).dot("k",2,3,2)
        self.assertEqual(len(p.marks[0]['points']),33)
        with self.assertRaises(ValueError):p.dot("k",2,3,2)
        p.node["w"]=108
        p.node["x"]=60
        d=self.model(p.node)["groups"]["art"]["parts"][0]
        self.assertEqual(d['pts'][0],[6,32])
        self.assertEqual(d['pts'][-1],[114,68])
        for key in ["__proto__","frame","a--b","x.o",""]:
            p.marks[0]["id"]=key
            with self.assertRaises(ValueError):self.model(p.node)
        self.assertGreater(len(binning()["nodes"]),10)
        self.assertGreater(len(alignment()["nodes"]),10)

    def test_stacked_scripts_both_orders_without_rewriting_legacy_layout(self):
        fonts={"f0"+str(i):dict(ascent=800,descent=-200,widths={c:[500] for c in " XVabc12"}) for i in range(4)}
        for text in ("*X*_{abc}^{1}V","*X*^{1}_{abc}V"):
            tag=dict(kind="label",id="n",x=9,y=20,align="start",size=10,text=text)
            doc=dict(width=150,height=70,font="f0",sizes={},colors={},nodes=[tag])
            view=lambda: drawing.render_model(doc,fonts)["groups"]["n"]["partbox"]
            old=view()
            self.assertNotEqual(old["sub1"][0],old["sup1"][0])
            tag["stack_scripts"]=True
            grouped=view()
            self.assertAlmostEqual(grouped["run2"][0],grouped["sub1"][2])
            self.assertAlmostEqual(grouped["sub1"][0],grouped["sup1"][0])
            self.assertLess(grouped["sup1"][1],grouped["sub1"][1])
            self.assertGreater(old["run2"][0],grouped["run2"][0])

    def test_route_advice_handles_halos_and_junctions(self):
        def wire(k,a,b):
            return dict(kind="path",id=k,points=[a,b],arrow=2.9,stroke="#223344")
        ab=[(20,10),(45,35)]
        cd=[(20,35),(45,10)]
        nodes=[wire("edge",*ab),wire("halo",*cd),wire("wire",*cd),
               wire("branch",(45,35),(65,35)),wire("tilt",(70,88),(87,89))]
        scene=self.model(*nodes)
        self.assertEqual(drawing.flow_advice(dict(nodes=nodes),scene),
                         [["cross","edge","wire",32.5,22.5],["tilt","tilt","",78.5,88.5]])
        self.assertFalse(scene["notices"])

    def test_backwards_socket_after_a_long_drag(self):
        a=dict(kind="grid",id="a",x=180,y=54,w=26,h=20,rows=2,cols=3,fill="#BCD234")
        b=dict(kind="rect",id="b",x=64,y=54,w=30,h=23,fill="#BCD234")
        edge=dict(kind="link",id="flow",a="a--r1c1.e",b="b.w",route="x")
        nodes=[a,b,edge]
        def hints():return drawing.port_review(dict(nodes=nodes),self.model(*nodes))
        self.assertEqual([r[3] for r in hints()],["a.e","b.w"])
        edge.update(a="a--r1c1.w",b="b.e")
        self.assertEqual(hints(),[])
        edge.update(a="a--r1c1.e",b="b.w",route="direct",via=[[202,49],[202,97],[32,97],[32,54]])
        self.assertEqual(hints(),[])  # intentional return path
        a.update(frameGroup=True);edge.update(via=[])
        self.assertEqual([r[3] for r in hints()],["b.w"])

    def test_visual_proof_data_only(self):
        with tempfile.TemporaryDirectory() as t:
            tmp=Path(t)
            obj=dict(doc=dict(nodes=[art.slab("a",55,45,60,60)],colors={},width=122,height=90),
                     resources=dict(faces={},pictures={}))
            p=tmp/'offline.html'
            p.write_text('<script id="payload" type="application/json">'+json.dumps(obj)+'</script><script>throw 1</script>')
            dest=visual_proof.proof([p,p],tmp/'verify',width=260)
            with fitz.open(dest/'sheets.pdf') as d:self.assertEqual(len(d),2)
            self.assertEqual((dest/'1-silhouette.png').read_bytes(),(dest/'1-proof.png').read_bytes())
            self.assertTrue((dest/'compare.png').is_file())
            with self.assertRaises(FileExistsError):visual_proof.proof([p],dest)
            ref=str(dest/'1-proof.png')
            one=visual_proof.reference(ref+"@0,0,1,.5",260)
            self.assertEqual(one.width,260)
            self.assertLess(abs(one.height-260*90/122/2),1.1)
            second=visual_proof.proof([p],tmp/'comp',260,[ref])
            self.assertTrue((second/'field.png').is_file())
            pair=json.loads((second/'field.json').read_text())
            self.assertEqual([p["width"] for p in pair],[260,260])
            white=fitz.Pixmap(fitz.csRGB,4,3,b"\xff"*36,False)
            self.assertEqual(visual_proof.balance(white)["below_luma"]["225"],0)
            self.assertEqual(visual_proof.balance(white)["aspect"],.75)
            with fitz.open(second/'field.pdf') as f:
                self.assertIn('Reference 1',f[0].get_text())
                self.assertEqual(len(f[0].get_image_info()),2)
            for invalid in [ref+'@0,0,0,1',ref+'@0,0,1,2',p,dest/'sheets.pdf']:
                with self.assertRaises(ValueError):visual_proof.reference(invalid,260)
            with self.assertRaises(ValueError):visual_proof.proof([p],tmp/'bad',260,[ref]*4)
            self.assertFalse((tmp/'bad').exists())


class PaperAssets(unittest.TestCase):
    def test_only_selected_visible_placements(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            src=root/'toy.pdf'
            b=fitz.Pixmap(fitz.csRGB,9,7,b"\x21\x56\x80"*63,False).tobytes("png")
            with fitz.open() as f:
                f.new_page(width=120,height=120)
                p=f.new_page(width=120,height=120)
                r=p.insert_image((12,9,57,44),stream=b)
                p.insert_image((12,55,57,90),xref=r)
                p.insert_image((70,7,105,52),xref=r,rotate=90)
                f.save(src)
            r=paper_assets.run(src,"2",root/"inventory",[])
            self.assertEqual(len(r["placements"]),3)
            self.assertEqual(len({v["object"] for v in r["placements"]}),1)
            flat=next(i["id"] for i in r["placements"] if not i["transformed"])
            rotated=next(i["id"] for i in r["placements"] if i["transformed"])
            q=paper_assets.run(src,"1-2",root/"out",[flat])
            self.assertTrue((root/"out"/(flat+".png")).is_file())
            self.assertEqual(sum("file" in v for v in q["placements"]),1)
            with self.assertRaises(ValueError):paper_assets.run(src,"2",root/"bad",[rotated])
            paper_assets.run(src,"2",root/"render",[rotated],True)
            with self.assertRaises(ValueError):paper_assets.run(src,"1",root/"skip",[flat])
            self.assertFalse((root/"bad").exists())
            self.assertEqual(paper_assets.pages("1-2,2",2),[1,2])
            for v in ["0","1-4","9-3","bad","1,,2"]:
                with self.assertRaises(ValueError):paper_assets.pages(v,2)
