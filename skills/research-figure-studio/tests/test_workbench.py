"""Tests for local retrieval, source binding, native geometry and user-controlled style."""
from pathlib import Path
import json,sys,tempfile,unittest
from copy import deepcopy
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'studio'),str(R/'scripts')]
import discover,evidence,drawing,paper,stylebook,kits,materials
from fontpack import make_fonts

def example():
    d=json.loads((R/'assets/selection.scene.json').read_text())
    d['font']='f0'
    return d

class RetrievalTests(unittest.TestCase):
    def test_explicit_separation_with_indirect_citation(self):
        def row(i,title,caption,refs=""):
            return dict(id=i,pdf=i+'.pdf',title=title,lead=title,sha256=i,refs=discover.clean(refs),
                        figures=[dict(page=3,figure="4",caption=caption,method=12)])
        a=row("a","Local distortion suppression for images","Overall pipeline","Reference memory for surface registration")
        b=row("b","Reference memory for surface registration","The overall pipeline")
        c=row("c","Efficient city navigation by feature maps","Input point cloud and invariant grid projection")
        text="Noise estimation in images.\nWe compare baselines [1] using 46.7 91.2\n[p.4] References\n[1] Author. Local distortion suppres-\nsion for images."
        res=discover.rank(text,[a,b,c],"","point cloud grid",n=3)
        self.assertEqual(res["science"][0]["id"],"a")
        self.assertTrue(any("正文" in x for x in res["science"][0]["reasons"]))
        self.assertTrue(any("前作" in x for x in next(r for r in res["science"] if r["id"]=="b")["reasons"]))
        self.assertEqual(res["visual"][0]["id"],"c")
    def test_manuscript_only_and_chinese_visual_terms(self):
        target=dict(id="a",pdf="a.pdf",title="An example study of image search",lead="image search",sha256="a",refs="",
                    figures=[dict(page=2,figure="1",caption="Flow around a prototype memory bank",method=12)])
        auto=discover.rank("Prototype retrieval with many prototypes.",[target])
        self.assertIn("prototype",auto["auto_terms"])
        self.assertEqual(auto["visual"][0]["id"],"a")
        self.assertEqual(discover.rank("",[target],"","原型检索")["visual"][0]["id"],"a")
        self.assertTrue(discover.number_in_group("[2, 5–11, 16]","7"))
        self.assertFalse(discover.number_in_group("[2, 5–11, 16]","1"))
    def test_visual_scout_reranks_comparison(self):
        f=lambda text,val:discover.method_score(dict(caption=text,score=val,figure="1"),"")
        self.assertLess(f("Figure 1. Comparison of existing approaches",18),f("Figure 2. Overview of our method",14))
    def test_bilingual_queries(self):
        for q,key in [("双向映射","pair"),("残差校正","residual"),("prototype retrieval","memory"),("feature modulation","gate"),("knowledge distillation","distill")]:
            self.assertEqual(discover.rank("",[],q)["designs"][0]["id"],key)
        self.assertEqual(discover.rank("",[],like="graph")["designs"][0]["id"],"graph")
    def test_valid_design_links(self):
        ids={it["meta"][0] for it in kits.basic()}|set(materials.ITEMS)
        self.assertEqual(len(ids),61)
        self.assertEqual(len({t["id"] for t in discover.DESIGNS}),len(discover.DESIGNS))
        for recipe in discover.DESIGNS:
            self.assertTrue(recipe["kits"] and set(recipe["kits"])<=ids)
            self.assertTrue(recipe["action"] and recipe["check"])
    def test_native_groups_preserve_anchors(self):
        fonts=make_fonts("",cn=False)["faces"]
        for name in [r["meta"][0] for r in kits.basic()]+list(materials.ITEMS):
            d=example();d.update(width=480,height=300)
            d["nodes"]=kits.instantiate(name,"one",119,150)+kits.instantiate(name,"two",350,150,width=130)
            s=drawing.render_model(d,fonts)
            self.assertFalse([x for x in s['notices'] if x[1] in ("anchor","glyph","bounds")],name)
            self.assertEqual(len(d['nodes']),len(s['groups']))
            for node in d['nodes']:
                for k in ("a","b"):
                    if k in node:self.assertTrue(node[k].startswith(node['id'][:3]+"_"))

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.f=self.root/"compute.py"
        self.f.write_text("start = 123\nleft = scale(aa)\nright = divide(bb)\nfinish()\n")
        self.d=example()
    def prepare(self,loc,snippets=False):
        r=json.loads((R/"assets/selection.checks.json").read_text())
        r[0]["code"]=[dict(file=self.f.name,**loc)]
        self.d["manuscript"]=paper.manuscript(self.d,R/"assets/selection.example.txt",r)
        return evidence.bind(self.d,self.root,snippets)[0]["sources"][0]
    def test_local_anchors_and_changed_lines(self):
        s=self.prepare({"lines":[2,3],"find":"scale("})
        self.assertNotIn(str(self.root),json.dumps(self.d))
        self.assertNotIn("scale(",json.dumps(self.d))
        self.assertEqual(evidence.source_status(s,self.root),("unchanged",[2,3]))
        text=self.f.read_text()
        self.f.write_text(text+"additional()\n")
        self.assertEqual(evidence.source_status(s,self.root)[0],"other-lines")
        self.f.write_text("# header\n"+text)
        self.assertEqual(evidence.source_status(s,self.root),("moved",[3,4]))
        self.f.write_text("# header\n"+text+text)
        self.assertEqual(evidence.source_status(s,self.root)[0],"ambiguous")
        self.f.write_text(text.replace("divide","subtract"))
        self.assertEqual(evidence.verify(self.d,self.root)[0]["status"],"changed")
        self.f.unlink()
        self.assertEqual(evidence.source_status(s,self.root)[0],"unavailable")
    def test_public_location_and_explicit_excerpts(self):
        s=self.prepare({"find":"divide(bb)","url":"https://example.org/source#L3","status":"simplified"},True)
        self.assertEqual(s["excerpt"],"right = divide(bb)")
        self.assertEqual(s["status"],"simplified")
        for arg in ({"lines":[3,1]},{"find":"="},{"find":"none"},{"lines":[1,3],"url":"file:///private/path"}):
            with self.assertRaises(ValueError):self.prepare(arg)
    def test_path_boundary(self):
        (self.root/"sub").mkdir()
        (self.root/"sub/link.py").symlink_to(self.f)
        for item in ["../compute.py","link.py",str(self.f),".key.py","input.exe"]:
            with self.assertRaises(ValueError):evidence.read_source(self.root/"sub",item)
    def test_wrapped_text(self):
        raw=self.root/"body.txt";raw.write_text("first\nrow selection, followed by\nnormaliza-\ntion.\n[p.2] next")
        m=paper.manuscript(self.d,raw,[dict(name="Rows",ids=["input_name"],evidence="row selection, followed by normalization",require=["Inputs"])])
        self.assertIn("normalization",m['checks'][0]['excerpt'])

    def test_pdf_excerpt_centers_on_the_match(self):
        text=("The same first word. "*25)+"The new\nprojected values include re-\nconstruction. End"
        selected=paper.clip(text,"The new projected values include reconstruction")
        self.assertIn("new projected values include reconstruction",selected)
        self.assertLessEqual(selected.index("The new"),36)
        self.assertIn(r"\Omega",paper.clip("x"*100+r" \Omega = 0", "Ω=0"))
    def test_pin_edition_does_not_confuse_cell_and_matrix(self):
        rule=dict(name="Row",ids=["row2"],edge=["input","subset"],evidence="只取第 2 行和第 5 行")
        def find(**fields):
            return paper.manuscript(self.d,R/"assets/selection.example.txt",[dict(rule,**fields)])["checks"][0]
        self.assertEqual(find()["pins"],["input--r2c5","subset--r1c1"])
        self.assertNotIn("pins",find(pins=False))
        self.assertEqual(find(pins=["","subset--r1c1"])["pins"][0],"")
        with self.assertRaises(ValueError):find(pins=["other--r2c5",""])
    def test_split_first_word_and_page_break(self):
        raw=self.root/"body.txt"
        raw.write_text("paper\nre-\nconstruction at stage two\n[p.2] first token")
        def find(key):return paper.manuscript(self.d,raw,[dict(name="Rows",ids=["input_name"],evidence=key,require=["Inputs"])])['checks'][0]
        self.assertIn("reconstruction",find("reconstruction at stage two")['excerpt'])
        self.assertEqual(find("two first token")['excerpt'],"")

class DesignTests(unittest.TestCase):
    def test_styles_only_shared_fields(self):
        target=example();target["protectedRoles"]=["selected"];target["nodes"][3]["locked"]=True
        p=stylebook.capture({"doc":example(),"resources":{"families":["Serif"]}},"Example")
        self.assertNotIn('nodes',p)
        p["colors"].update(feature="#AA5500",extra="#FFFFFF",selected="#005500",operation="#000000")
        p["sizes"]["caption"]=8.25
        stylebook.apply(target,p,["Sans","Serif"])
        self.assertEqual(target["font"],"f1");self.assertNotIn('extra',target["colors"])
        self.assertEqual(target["colors"]["feature"],"#AA5500")
        self.assertEqual(target["colors"]["selected"],example()["colors"]["selected"])
        self.assertEqual(target["colors"]["operation"],example()["colors"]["operation"])
        self.assertEqual(target["sizes"]["caption"],8.25)
    def test_layout_advice_keeps_heterogeneous_data(self):
        d=example();fonts=make_fonts("",cn=False)['faces']
        self.assertEqual(drawing.inspector_read(d,drawing.render_model(d,fonts)),[])
        d['inspection']=[{"ids":["input","output"],"fields":["fill","y"]}]
        d['nodes'][-1]['x']=1.7
        d['nodes'][4]['y']=54
        before=deepcopy(d)
        hints=drawing.inspector_read(d,drawing.render_model(d,fonts))
        self.assertEqual({r[1] for r in hints},{"style","align","near"})
        self.assertEqual(before,d)
        d['publication']={"at":1};d["inspection"][0]["layout"]=0
        self.assertEqual([v[1] for v in drawing.inspector_read(d,drawing.render_model(d,fonts))],["near"])
    def test_required_inputs_do_not_follow_what_is_already_drawn(self):
        d=example();rule=dict(ids=["pool"],name="Both",inputs=["input","subset"],evidence="逐列求均值")
        d["manuscript"]=paper.manuscript(d,R/"assets/selection.example.txt",[rule])
        self.assertEqual(drawing.operator_inputs(d),{"pool":["input"]})
        wire=dict(kind="link",a="input.e",b="pool.w",id="second",arrow=0)
        d["nodes"].append(wire)
        self.assertIn("pool",drawing.operator_inputs(d))
        wire["arrow"]=3
        self.assertFalse(drawing.operator_inputs(d))
        wire["hidden"]=True
        self.assertIn("pool",drawing.operator_inputs(d))
        with self.assertRaises(ValueError):paper.manuscript(d,R/"assets/selection.example.txt",[dict(rule,inputs=["absent"])])
    def test_symbol_and_baseline_warnings(self):
        d=example()
        fonts=make_fonts("",cn=False)["faces"]
        d["nodes"].extend([dict(id="letter",kind="label",text="*X*",x=0,y=30,parent="input"),
                            dict(id="prod",kind="label",text="*X* · σ(*W*)",x=0,y=0,parent="pool"),
                            dict(id="gate",kind="label",x=30,y=10,text="If growth rate > t")])
        def inspect():return [a[1] for a in drawing.inspect_connections(d,drawing.render_model(d,fonts))]
        self.assertCountEqual(inspect(),["basis","operand"])
        d["nodes"][-1]["text"]="If growth rate from last epoch > t"
        d["nodes"].append(dict(id="feed",a="input.e",b="pool.w",kind="link"))
        self.assertNotIn("operand",inspect());self.assertNotIn("basis",inspect())
    def test_independent_operators_and_explanation(self):
        d=example()
        fonts=make_fonts("",cn=False)["faces"]
        def hints():
            return [v[1] for v in drawing.inspect_connections(d,drawing.render_model(d,fonts))]
        a,b=(next(n for n in d["nodes"] if n["id"]==k) for k in ("row2","row5"))
        a.update(dash=True,joinOp="add")
        b.update(dash=True,stroke="edge",joinOp="blend")
        self.assertNotIn("operator",hints()) # different rows
        a["b"]=b["b"]
        self.assertIn("operator",hints())
        b["joinOp"]="add"
        self.assertNotIn("operator",hints())
        del b["joinOp"]
        self.assertIn("converge",hints())
        d["nodes"].append(dict(id="middle",kind="label",x=102,y=53,text="A long explanation divides two parallel branches"))
        self.assertIn("corridor",hints())
        d["nodes"][-1].update(keepNote=True)
        self.assertNotIn("corridor",hints())
    def test_geometry_and_low_contrast(self):
        d=example();fonts=make_fonts("",cn=False)['faces']
        self.assertFalse(drawing.inspect_connections(d,drawing.render_model(d,fonts)))
        pool=next(n for n in d["nodes"] if n["id"]=="pool")
        pool["fill"]="#010203"
        d['nodes'].append(dict(id="interloper",kind="rect",x=140,y=53,w=11,h=11,fill="#AABBCC"))
        scene=drawing.render_model(d,fonts)
        self.assertEqual({v[1] for v in drawing.inspect_connections(d,scene)},{"through","contrast"})
        d['nodes'][-1]['backplate']=True
        self.assertEqual({v[1] for v in drawing.inspect_connections(d,scene)},{"contrast"})
        pool.update(kind="encoder")
        next(n for n in d["nodes"] if n["id"]=="pool_label")["x"]=1.5
        self.assertFalse([v for v in drawing.inspector_read(d,drawing.render_model(d,fonts)) if v[1]=="near"])

    def test_style_validation(self):
        x={"type":"rfs-style-1","name":"x","family":"Arial","colors":{},"sizes":{"body":9}}
        self.assertEqual(stylebook.check(x)["preference"],"")
        for g,value in [("colors",{"edge":"red"}),("sizes",{"body":True}),("sizes",{"body":float("inf")})]:
            with self.assertRaises(ValueError):stylebook.check(dict(x,**{g:value}))

if __name__=="__main__":unittest.main()
