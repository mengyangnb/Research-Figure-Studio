"""Regression checks for evidence linked to visible text, branches, ports and saved variants."""
from pathlib import Path
import json, sys, unittest, tempfile, subprocess, copy
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'studio')]
import paper, preflight
def asset(name):
    return json.loads((ROOT/'assets'/('selection.'+name+'.json')).read_text())
class Preflight(unittest.TestCase):
    def setUp(self):
        self.doc=asset("scene")
        self.doc["manuscript"]=paper.manuscript(self.doc,ROOT/"assets/selection.example.txt",asset("checks"))
        self.nodes={k["id"]:k for k in self.doc["nodes"]}
        self.rules=self.doc["manuscript"]["checks"]
        self.link=self.nodes["to_output"]
    def codes(self):
        return [e['code'] for e in preflight.audit(self.doc)]
    def test_saved_label(self):
        n=self.nodes["subset_name"]
        n.update(text="*Rows* 2 and 5",parts={"run2":{"text":" 2 and 3"}})
        self.assertIn("equation",self.codes())
        self.assertEqual(preflight.label(n),"*Rows* 2 and 3")
        self.assertEqual(preflight.label(dict(text="x_{i}\ny^{2}",parts={"sub1":{"text":"k"},"sup1":{"text":"3"}})),"x_{k}\ny^{3}")
        self.assertEqual(preflight.literal(r"$\mathbf{\Delta} \to \Omega− a$"),"Δ→Ω-a")
    def test_phrase_and_direction(self):
        self.assertFalse(self.codes())
        self.rules[1]["require"]=["Previous label"]
        self.link["arrow"]=0
        self.assertEqual(self.codes(),['phrase','arrow'])
        self.rules[2]["directed"]=False
        self.assertEqual(self.codes(),['phrase'])
        self.link["a"],self.link["b"]=self.link["b"],self.link["a"]
        self.assertEqual(self.codes(),['phrase','edge'])
    def test_ports(self):
        self.rules[2]["pins"]=["","output--r2c1"]
        self.link["b"]="output--r3c1.left"
        self.assertEqual(self.codes(),['pin'])
        self.link["b"]="output--r2c1.right"
        self.assertFalse(self.codes())
        self.nodes["output"]["hidden"]=True
        self.assertEqual(self.codes(),['endpoint'])
    def test_conditional_input(self):
        self.rules.append(dict(name="consumer",ids=["output"],inputs=["pool"],excerpt="receives it"))
        self.assertFalse(self.codes())
        self.link.update(arrow=0)
        self.assertEqual(self.codes(),['arrow','input'])
    def test_source_conflict(self):
        self.rules[0]["sources"]=[dict(status="conflict")]
        self.assertEqual(self.codes(),['conflict'])
        self.rules[0]["excerpt"]=""
        self.assertEqual(self.codes(),['unlocated'])
    def test_both_print_widths(self):
        p=asset("narrow");p["overrides"]["to_output"]={"hidden":True}
        paper.add_layout(self.doc,p)
        orig=copy.deepcopy(self.doc)
        got=preflight.validate(self.doc,emit=lambda *a:None)
        self.assertEqual([(r['view'],r['code']) for r in got],[("alternate","hidden")])
        self.assertEqual(orig,self.doc)
        with self.assertRaisesRegex(ValueError,"Review the manuscript"):
            preflight.validate(self.doc,True,emit=lambda *a:None)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as td:
            dst=Path(td)/"Test.html"
            cmd=[sys.executable,"studio/build.py","assets/selection.scene.json","--out",str(dst),
                 "--strict-evidence","--paper","assets/selection.example.txt",
                 "--single-layout","assets/selection.narrow.json","--bindings","assets/selection.checks.json"]
            subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,check=True)
            prior=dst.read_bytes()
            broken=asset("checks");broken[1]["require"]=["bad label"]
            src=Path(td)/"checks.json";src.write_text(json.dumps(broken))
            fail=subprocess.run(cmd[:-1]+[str(src)],cwd=ROOT,capture_output=True,text=True)
            self.assertNotEqual(fail.returncode,0)
            self.assertIn("phrase",fail.stdout);self.assertIn("input_name",fail.stdout)
            self.assertEqual(dst.read_bytes(),prior)
    def test_literal_mention(self):
        for rule in self.rules:rule["mode"]="mention"
        self.rules[1]["excerpt"]=""
        self.assertFalse(preflight.audit(self.doc,mentions=False))
        with self.assertRaisesRegex(ValueError,"explicit"):
            preflight.validate(self.doc,True)
if __name__=="__main__":
    unittest.main()
