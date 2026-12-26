"""Scientific invariants of the constructed three-camera case."""
from pathlib import Path
import unittest, sys, math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'assets'))
import visibility as vis

class Visibility(unittest.TestCase):
    def test_first_surface_hit_and_readout(self):
        obs=vis.compute()
        self.assertEqual([v['visible'] for v in obs['views']],[0,1,1])
        self.assertAlmostEqual(obs['mean'],7)
        self.assertAlmostEqual(obs['naive'],16/3)
        for v in obs['views']:
            self.assertAlmostEqual(v['depth'],vis.elevation(v['hit'],vis.YQ),places=9)
            # Independently sample the open segment from the camera to its first hit.
            for i in range(1,1024):
                t=i/1024
                x=v['x']*(1-t)+v['hit']*t
                z=v['z']*(1-t)+v['depth']*t
                self.assertGreater(z,vis.elevation(x,vis.YQ))
        self.assertAlmostEqual(obs['views'][0]['hit'],.200059223,places=8)
    def test_projected_coordinate_is_bound_to_the_correct_sample(self):
        obs=vis.compute()
        doc,plans=vis.build(obs)
        nodes={n['id']:n for n in doc['nodes']}
        self.assertFalse(any(n['kind']=='image' for n in doc['nodes']))
        self.assertEqual(nodes['value']['text'],'(9 + 5) / 2 = 7')
        first,second=plans['reading']
        self.assertFalse(set(first['sameMark'])&set(second['sameMark']))
        for v in obs['views']:
            key=v['id']
            self.assertEqual(nodes['keep'+key]['text'],str(v['visible']))
            m={m['id']:m for m in nodes['profile']['marks']}
            px,py=m[key+'Ray']['points'][-1]
            self.assertAlmostEqual(px,11+164*v['hit'],places=4)
            self.assertAlmostEqual(py,121-164*v['depth'],places=4)
            role='q' if v['visible'] else 'r'
            self.assertEqual([m[role]['x'],m[role]['y']],[px,py])
            self.assertEqual(nodes['mark'+key]['fill'],m[role]['fill'])
if __name__=='__main__':unittest.main()
