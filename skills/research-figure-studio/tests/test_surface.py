"""Native surface and aligned-profile correctness. All inputs are constructed."""
import unittest
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/"studio"),str(root/"assets")]
from illustrate import surface
from registered import records,mesh,registered,target
import drawing

class SurfaceTests(unittest.TestCase):
    def setUp(self):
        self.vertices=[(0,0,0),(2,0,0),(2,1,0),(0,1,0),(3,0,.5)]
        self.faces=[(0,1,2,3),(1,4,2)]

    def make(self,*faces,**kw):
        return surface("part",70,50,80,45,self.vertices,faces or self.faces,**kw)

    def test_indices_and_scope(self):
        allfaces={p["id"]:p for p in self.make()["marks"]}
        subset=self.make(visible=[1])["marks"]
        self.assertEqual([allfaces['f1']],subset)
        self.assertNotEqual(0,allfaces['f0']['tone'])
        self.assertEqual(0,self.make(palette=["#C00000","#007700"])["marks"][0]['tone'])

    def test_recolor_seams_and_anchors(self):
        a=self.make(palette={0:"#4378A1",1:"#308075"})
        a['parts']={"f1":{"fill":"#AC4323"}}
        doc=dict(width=180,height=120,colors={},nodes=[a,dict(kind="rect",id="end",x=150,y=60,w=10,h=10),
            dict(kind="link",id="line",a="part--f1.e",b="end.w",gap=0)])
        r=drawing.render_model(doc,{})
        self.assertFalse(r['notices'])
        g=r['groups']['part']
        p=next(t for t in g['parts'] if t['part']=='f1')
        self.assertEqual(p['fill'],p['stroke'])
        self.assertEqual(p['stroke'],'#AC4323')
        self.assertAlmostEqual(r['groups']['line']['parts'][0]['pts'][0][0],g['partbox']['f1'][2])

    def test_bad_faces(self):
        for face in [(0,0,1),(0,1,90),(1,2),(-1,1,2),(1.1,2,3)]:
            with self.assertRaises(ValueError):self.make(face)
        for kw in (dict(visible=[]),dict(accent=[2]),dict(light=(0,0,0))):
            with self.assertRaises(ValueError):self.make(**kw)

    def test_same_tooth_and_phase(self):
        rows,median,errors=records()
        maxima=list(map(max,errors))
        self.assertEqual(maxima.index(max(maxima)),target)
        self.assertEqual(errors[target].index(max(errors[target])),13)
        xyz,faces,cols=mesh(rows)
        self.assertEqual(len(faces),len(cols))
        self.assertEqual(len(registered()['nodes'][3]['marks']),len(faces))
        for f in faces:
            self.assertTrue(0<=min(f)<=max(f)<len(xyz))
    def test_one_change_propagates_to_all_views(self):
        lo,hi=({n["id"]:n for n in registered(depth)["nodes"]} for depth in (.095,.175))
        def mark(doc,key,name):
            return next(m for m in doc[key]["marks"] if m["id"]==name)
        face='f'+str((11*24+13)*8)
        self.assertNotEqual(mark(lo,'wheel',face)['points'],mark(hi,'wheel',face)['points'])
        for doc in (lo,hi):
            top,low=mark(doc,'profiles','gapMark')['points']
            self.assertAlmostEqual(doc['dent']['y'],33+low[1]+11,places=4)
            self.assertAlmostEqual(doc['gapSize']['y'],33+(top[1]+low[1])/2,places=4)
            self.assertEqual(mark(doc,'residuals','t12_p13')['tone'],0)
        self.assertGreater(hi['dent']['y'],lo['dent']['y'])
        self.assertLess(mark(hi,'residuals','max1')['w'],mark(lo,'residuals','max1')['w'])
        self.assertNotEqual(mark(hi,'residuals','t12_p11')['tone'],mark(lo,'residuals','t12_p11')['tone'])
        with self.assertRaises(ValueError):registered(1.0)

if __name__=="__main__":unittest.main()
