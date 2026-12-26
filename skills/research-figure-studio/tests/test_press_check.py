"""A gap is a clue for a human reader. It is not an aesthetic score."""
import io,json,sys,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'studio'),str(ROOT/'scripts')]
import press_check
import numpy as np
from PIL import Image
class PressTests(unittest.TestCase):
    def test_interior_only(self):
        f=np.ones(200);f[35:58]=0;f[125:141]=0;f[-32:]=0;f[80:95]=0;f[:39]=0
        self.assertEqual(press_check.ledger(f,100),[{'start':62.5,'end':70.5,'pt':8.0}])
    def test_no_type_and_real_break(self):
        def png(a):
            s=io.BytesIO();Image.fromarray(a).save(s,format='PNG');return s.getvalue()
        a=np.zeros((128,96,3),dtype='uint8');a[52:72]=255
        same=png(a)
        b=press_check.sample(same,same,96,128)
        self.assertEqual(b['labelShare'],0)
        self.assertEqual(b['y'][0]['pt'],20)
        self.assertEqual(b['x'],[])
        a[40:50]=255
        self.assertAlmostEqual(press_check.sample(same,png(a),96,128)['labelShare'],10/108,places=4)
        with self.assertRaises(ValueError):press_check.sample(same,png(a[:100]),96,128)
    def test_offline_gallery_does_not_modify_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'print'
            f=Path(tmp)/'a.html'
            subprocess.run([sys.executable,'studio/build.py','assets/selection.scene.json','--plans','assets/selection.plans.json','--out',str(f)],cwd=ROOT,check=True,capture_output=True)
            before=f.read_bytes()
            report=press_check.build(f,out)
            self.assertEqual(before,f.read_bytes())
            self.assertEqual(len(report),3)
            self.assertEqual(sum(v['active'] for v in report),1)
            self.assertTrue(all(v['labelShare']>0 for v in report))
            self.assertEqual(json.loads((out/'pressure.json').read_text()),report)
            self.assertNotIn('https:',(out/'index.html').read_text())
            self.assertEqual(len(list(out.glob('*.png'))),9)
            with self.assertRaises(FileExistsError):press_check.build(f,out)
    def test_neighbors_are_reference_only_and_separate_from_proof(self):
        import neighbors,atlas
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);work=d/'press';work.mkdir();idx=d/'index.json'
            rows=[]
            for i in range(4):
                a=np.full((68,112,3),245,dtype=np.uint8)
                if i<2:a[12:38,4+3*i:53+i]=23
                else:a[4:66,68+i:98]=23
                f=d/('chart '+str(i)+'.png');Image.fromarray(a).save(f)
                rows.append({'id':'sample'+str(i),'file':f.name,'category':'all','title':'<test> matching projection','caption':'shared correspondence',
                    'sha256':atlas.digest(f.read_bytes()),'split':'ref'})
            (work/'1-proof.png').write_bytes((d/'chart 0.png').read_bytes())
            atlas.save(idx,rows+[dict(rows[1],id='zzcopy')])
            method=d/'paper.txt';method.write_text("correspondence private line not for export")
            html=neighbors.compare(work,[dict(index=1,active=True)],idx,method,'projection')
            facts=atlas.read(work/'neighbors.json')
            self.assertEqual(len(facts),2)
            self.assertEqual(facts[0]['id'],'sample1')
            self.assertEqual(len(set(v['sha256'] for v in facts)),2)
            self.assertNotIn('private line',html)
            self.assertIn('&lt;test&gt;',html)
            self.assertNotIn(str(d),html)
            self.assertIn('chart%201.png',html)
            self.assertNotIn('sample0',str(facts))
            self.assertFalse(list(work.glob('chart*')))
            data=(d/'chart 0.png').read_bytes()
            for bad in ({'id':'test_6'},{'split':'test'},{'file':'../external.jpg'},{'sha256':'misread'}):
                atlas.save(idx,[dict(rows[1],**bad)])
                with self.assertRaises(ValueError):neighbors.choose(idx,data,'matching projection')
            atlas.save(idx,rows)
            self.assertEqual(neighbors.choose(idx,data,'zzunrelated'),[])
