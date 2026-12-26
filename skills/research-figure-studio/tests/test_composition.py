"""Evidence-preserving layouts, local reference split and independent rollback contracts."""
import tempfile,unittest,json,copy,subprocess,sys,zipfile,io,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'studio')]
import atlas,critic,concept,editions,drawing,handoff,codex_bridge
from fontpack import make_fonts
def selection():
    doc=critic.read(ROOT/'assets/selection.scene.json')
    doc.update(font='f0')
    return doc,critic.read(ROOT/'assets/selection.plans.json')
def ballot(values,blocks=()):
    return {k:dict(scores=dict(zip(critic.AXES,a)),blocking=k in blocks,reading='fixture reading',evidence='fixture method evidence',fix='fixture revision note') for k,a in values.items()}

class Layouts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fonts=make_fonts('Selection rows mean Demo')['faces']
    def test_three_distinct_views(self):
        doc,p=selection();before=copy.deepcopy(doc)
        data=editions.propose(doc,self.fonts,p)
        self.assertEqual(len({x['metrics']['shape'] for x in data['frames']}),3)
        for i in range(3):
            alt=editions.project(doc,i)
            self.assertEqual(editions.graph(alt),editions.graph(before))
            self.assertEqual(drawing.layout_review(alt,drawing.render_model(alt,self.fonts)),[])
        self.assertEqual(editions.project(doc,0)['nodes'],before['nodes'])
    def test_reading_tracks_cell_and_nonexistent_witness(self):
        d,p=selection()
        verdict=editions.propose(d,self.fonts,p)
        self.assertEqual(len(verdict['reading']),2)
        self.assertEqual(verdict['frames'][0]['metrics']['readingNotes'],[])
        d2,p2=selection()
        p2['reading'][0]['path'][0]='input--r7c3'
        with self.assertRaisesRegex(ValueError,'visible'):editions.propose(d2,self.fonts,p2)
        for bad in [{'name':'x','mark':['a']},{'name':'x','path':['a']},{'name':'x','path':['a','b'],'forward':'yes'}]:
            with self.assertRaises(ValueError):editions.story_rules(dict(reading=[bad]))
    def test_only_declared_marks_follow_the_printed_fill(self):
        doc,p=selection()
        rules=editions.story_rules(p)
        self.assertEqual(rules[0]["sameMark"],["input--r2c3","subset--r1c3"])
        source=editions.index(doc)["input"]
        source["parts"]={"r2c4":{"fill":"#cd3366"}}
        resolve=lambda:drawing.reading_review(doc,drawing.render_model(doc,self.fonts),rules)
        self.assertEqual(resolve(),[])
        source["parts"]["r2c3"]={"fill":"#cd3366"}
        self.assertEqual(resolve(),[[rules[0]["name"],"differentInk","subset--r1c3"]])
        sub=editions.index(doc)["subset"]
        sub["parts"]={"r1c3":{"fill":"#CD3366"}}
        self.assertEqual(resolve(),[])
        sub["parts"]["r1c3"]["fill"]=""
        self.assertEqual(resolve()[0][1],"noFill")
        with self.assertRaisesRegex(ValueError,"visible"):editions.metric(doc,self.fonts,{},None,[],rules)
    def test_mark_declarations_are_small_explicit_and_paintable(self):
        doc,p=selection()
        for keys in ([],["input"],["input","input"],["input","other"],None):
            with self.assertRaises(ValueError):
                editions.story_rules(dict(reading=[dict(name="test",path=["input","subset"],sameMark=keys)]))
        for bad in ("input","input--shadow","subset_name","pool--body","to_output","noID"):
            with self.assertRaisesRegex(ValueError,"visible"):
                editions.checkpoint(doc,[dict(name="test",sameMark=[bad,"subset--r1c4"])])
    def test_questions_tie_back_to_visible_evidence(self):
        doc,p=selection()
        rules=editions.story_rules(p)
        editions.checkpoint(doc,rules)
        self.assertNotIn('watch',p['reading'][0]['test'])
        self.assertEqual(dict(rules[0]['test']['watch'])['input--r3c3']['selected'],[2,5])
        rules[0]['test']['compare']=['input--r7c3']
        notes=drawing.reading_review(doc,drawing.render_model(doc,self.fonts),rules)
        self.assertEqual(notes[0][1:],['missing','input--r7c3'])
        p['reading'][0]['test']['show']=['unknown']
        with self.assertRaisesRegex(ValueError,'visible'):editions.propose(doc,self.fonts,p)
    def test_invalid_quiz_is_rejected(self):
        sample={'ask':'Which item?','answer':'The marked one','show':['pool']}
        for delta in ({'show':[]},{'ask':3},{'compare':['pool']},{'show':[None]},{'compare':'x'},{'extra':False},{'answer':''},{'show':['u']*9}):
            with self.assertRaises(ValueError):
                editions.story_rules({'reading':[dict(name='test',path=['a','b'],test={**sample,**delta})]})
    def test_scope_and_direction(self):
        d,p=selection()
        sc=drawing.render_model(d,self.fonts)
        cues=[{'name':'two rows','mark':['subset'],'covers':['input','pool']},
              {'name':'follow','path':['output','input'],'forward':True}]
        warnings=drawing.reading_review(d,sc,cues)
        self.assertEqual([r[1] for r in warnings],['span','span','jump','back'])
        self.assertEqual([],drawing.reading_review(d,sc,[dict(name='span',mark=['input','output'],covers=['pool','subset'])]))
        d['nodes'][1]['hidden']=True
        self.assertEqual('missing',drawing.reading_review(d,sc,cues)[0][1])
    def test_scope_orphan_when_layout_changes(self):
        d,p=selection();sc=drawing.render_model(d,self.fonts)
        marker=dict(box=[0,2,300,3]);sc['groups']['bar']=marker
        cue=dict(name='rows',mark=['bar'],covers=['input','output'])
        self.assertIn(['rows','far','output'],drawing.reading_review(d,sc,[cue]))

    def test_auto_groups(self):
        doc,p=selection();p.pop('variants')
        data=editions.propose(doc,self.fonts,p)
        self.assertEqual(3,len(data['frames']))
        self.assertIn('row5',data['blocks']['rows'])
        self.assertIn('pool_label',data['blocks']['operation'])
    def test_independent_narrow_page(self):
        import paper
        d,p=selection();paper.add_layout(d,critic.read(ROOT/'assets/selection.narrow.json'))
        initial=paper.alternate(d)
        editions.propose(d,self.fonts,p)
        for i in range(3):
            narrow=paper.alternate(editions.project(d,i))
            self.assertEqual(initial['nodes'],narrow['nodes'])
            self.assertEqual(initial['height'],narrow['height'])
    def test_magnify_registered_witness(self):
        d,_=selection();root=editions.index(d)['input']
        root.update(layers=3,step=2,lift=[1,2],parts={'r5c5':{'fill':'guide'}})
        ports=editions.index(d)['row5'];ports['a_offset']=[.6,-.2]
        before=drawing.render_model(d,self.fonts)
        def pt(scene):
            return editions.center(drawing.reading_box(scene,'input--r5c5'))
        c=pt(before)
        d['nodes'].append(dict(kind='rect',id='point',parent='input',x=c[0]-root['x'],y=c[1]-root['y'],w=2,h=2,fill='guide'))
        d['nodes'].append(dict(kind='label',id='tip',parent='input',x=0,y=0,align_to={'x':['point',1]},text='x',size='caption'))
        editions.magnify(d,{'input':1.5})
        after=drawing.render_model(d,self.fonts);n=editions.index(d)
        for a,b in zip(pt(after),editions.center(drawing.reading_box(after,'point'))):
            self.assertAlmostEqual(a,b,places=4)
        self.assertEqual([n['point']['w'],root['step'],n['tip']['align_to']['x'][1]],[3,3,1.5])
        self.assertEqual(ports['a_offset'],[.9,-.3])
        self.assertEqual([root['lift'],n['tip']['size'],ports['a']],[[1,2],'caption','input--r5c5.e'])
    def test_unsafe_magnifications_rejected(self):
        d,p=selection()
        for x in (0,-2,True,float('nan'),float('inf'),'2'):
            with self.assertRaises(ValueError):editions.magnify(d,{'input':x})
        for obj in ('heading','missing','row2'):
            with self.assertRaises(ValueError):editions.magnify(d,{obj:2})
        for override in (dict(locked=True),dict(parts={'r5c5':{'dx':2}})):
            eg=copy.deepcopy(d);editions.index(eg)['input'].update(override)
            with self.assertRaises(ValueError):editions.magnify(eg,{'input':2})
        eg=copy.deepcopy(d);editions.index(eg)['row5'].update(locked=True,a_offset=[1,2])
        with self.assertRaisesRegex(ValueError,'offset locked'):editions.magnify(eg,{'input':2})
        p['variants'][0]['patch']['input']['w']=61
        with self.assertRaisesRegex(ValueError,'either magnify'):editions.propose(d,self.fonts,p)
    def test_magnified_layered_grid_in_narrow_print(self):
        import paper
        d,p=selection();editions.index(d)['input']['layers']=3
        paper.add_layout(d,critic.read(ROOT/'assets/selection.narrow.json'))
        initial=paper.alternate(d)
        editions.propose(d,self.fonts,p)
        self.assertAlmostEqual(editions.index(editions.project(d,1))['input']['step'],2.091)
        for i in (1,0,2):
            d=editions.project(d,i)
            self.assertEqual(initial['nodes'],paper.alternate(d)['nodes'])
    def test_not_a_recolor(self):
        doc,p=selection()
        p['variants'][1]={'name':'red','patch':{'pool':{'fill':'#AA0000'}},'reroute':False}
        with self.assertRaisesRegex(ValueError,'distinct'):editions.propose(doc,self.fonts,p)
    def test_link_semantic_pin_immutable(self):
        d,p=selection()
        with self.assertRaises(ValueError):editions.patch(d,{'row2':{'a':'input--r3c5.n'}})
        with self.assertRaises(ValueError):editions.patch(d,{'input':{'selected':[2,3]}})
        with self.assertRaises(ValueError):editions.patch(d,{'pool_label':{'text':'unapproved'}})
        with self.assertRaises(ValueError):editions.patch(d,{'pool_label':{'hidden':True}})
    def test_missing_block(self):
        d,p=selection();p['fixed']=[]
        with self.assertRaisesRegex(ValueError,'heading'):editions.propose(d,self.fonts,p)
    def test_cannot_choose_collisions(self):
        d,p=selection();p.update(choose=1,reason='Should fail.')
        p['variants'][0]['patch']['pool']['x']=-10
        with self.assertRaisesRegex(ValueError,'Repair'):editions.propose(d,self.fonts,p)
    def test_no_mutation_of_scene_when_reviewed(self):
        d,p=selection();editions.propose(d,self.fonts,p)
        k=editions.sig(d)
        editions.project(d,1)
        self.assertEqual(k,editions.sig(d))

class Atlas(unittest.TestCase):
    def test_forbid_tests(self):
        with self.assertRaises(ValueError):atlas.validate(dict(split='test',id='abcd'))
        with self.assertRaises(ValueError):atlas.validate(dict(split='ref',id='test_5'))
        self.assertEqual(critic.read(ROOT/'studio/atlas.json')['groups']['all']['n'],298)
    def test_method_hits_relation(self):
        src=[dict(id='r1',split='local',title='Match aligned tokens by location',caption='Two inputs fuse tokens',file='a.png',category='vision'),
             dict(id='r2',split='local',title='Background',caption='Guess the context',file='b.png',category='brain')]
        hits=atlas.nearest(src,'Location of tokens','token',n=2)
        self.assertEqual(hits[0]['id'],'r1')
    def test_measure(self):
        try:import numpy
        except ImportError:self.skipTest('Optional NumPy not installed')
        p=ROOT/'assets/select-draft.png'
        m,c=atlas.measurement(p.read_bytes());self.assertGreater(m['ratio'],1.0);self.assertGreater(m['ink'],0)
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp);z=t/'local.zip'
            with zipfile.ZipFile(z,'w') as f:
                f.writestr('PaperBananaBench/diagram/ref.json',json.dumps([dict(split='ref',id='ref_1',category='example',path_to_gt_image='images/idea.png',visual_intent='private caption')]))
                f.writestr('PaperBananaBench/diagram/images/idea.png',p.read_bytes())
                f.writestr('PaperBananaBench/diagram/test.json',b'not valid json')
            data=atlas.learn(z,'School',t/'lib',True)
            self.assertNotIn('private caption',json.dumps(data))
            self.assertEqual(1,atlas.browse(t/'lib/local/index.json',t/'lib/profile.json',t/'lib/index.html'))
    def test_no_reference_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp);index=t/'refs.json'
            index.write_text(json.dumps([dict(split='ref',id='r1',file='../outside.png')]))
            with self.assertRaisesRegex(ValueError,'local'):list(atlas.sources(index))

class Concept(unittest.TestCase):
    def setUp(self):
        self.draft=ROOT/'assets/select-draft.png'
        size,sha,_=concept.probe(self.draft)
        scene=dict(title='Example',nodes=[dict(id='sample',x=60,y=75,w=40,h=30,kind='grid'),
                     dict(id='out',x=230,y=75,kind='label',text='readout'),
                     dict(id='e',kind='link',a='sample--r2c2.e',b='out.w')])
        self.plan=dict(canvas_px=size,draft_sha256=sha,width_pt=320,scene=scene,
                       verified=dict(required=['sample','out'],edges={'e':['sample--r2c2','out']},corrections=['Verify row.']))
    def test_native_only(self):
        doc,audit=concept.native(self.plan,self.draft)
        self.assertEqual(audit['raster_layers'],0);self.assertEqual(len(doc['nodes']),3)
        self.assertNotIn('draft_sha256',doc)
        self.plan['scene']['nodes'][0]['kind']='image'
        with self.assertRaisesRegex(ValueError,'raster'):concept.native(self.plan,self.draft)
    def test_bad_source_or_pin(self):
        self.plan['verified']['edges']['e'][0]='sample--r3c2'
        with self.assertRaisesRegex(ValueError,'directed'):concept.native(self.plan,self.draft)
        self.plan['draft_sha256']='bad'
        with self.assertRaisesRegex(ValueError,'match'):concept.native(self.plan,self.draft)

class Reader(unittest.TestCase):
    def test_cli_from_outside_project(self):
        # Also exercise 3.9's script reader (different from import for long UTF-8 lines).
        with tempfile.TemporaryDirectory() as tmp:
            run=subprocess.run([sys.executable,str(ROOT/'studio/critic.py'),'--help'],cwd=tmp,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertIn('decide',run.stdout)
    def test_hard_objection(self):
        row=ballot(dict(A=[4,4,4,4,4],B=[5,5,5,5,5]),['B'])
        self.assertEqual(critic.decide([row],'A')['chosen'],'A')
        self.assertIsNone(critic.decide([row],'A',{'A':['bad bounds']})['chosen'])
    def test_regression(self):
        for b in [[3,5,5,5,5],[5,5,5,3,5],[4,4,4,4,4]]:
            row=ballot(dict(A=[4,4,4,4,4],B=b))
            self.assertEqual(critic.decide([row],'A')['chosen'],'A')
        row=ballot(dict(A=[4,4,4,4,4],B=[4,5,4,4,4]))
        self.assertEqual(critic.decide([row],'A')['chosen'],'B')
    def test_strong_composition_preserves_innovation(self):
        for weak in [[5,3,5,5,5],[5,5,5,5,3]]:
            row=ballot(dict(A=[4]*5,B=weak))
            self.assertEqual(critic.decide([row],'A')['chosen'],'A')
        # A wrong original has no preservation right.
        row=ballot(dict(A=[4]*5,B=[5,3,5,5,4]),['A'])
        self.assertEqual(critic.decide([row],'A')['chosen'],'B')
    def test_self_contained_review_decision(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);target=path/'Figure.html';pack=path/'camera'
            subprocess.run([sys.executable,str(ROOT/'studio/build.py'),str(ROOT/'assets/selection.scene.json'),'--plans',
                str(ROOT/'assets/selection.plans.json'),'--out',str(target),'--proof'],check=True,capture_output=True)
            entries=critic.pack([target],pack,ROOT/'assets/selection.example.txt',True,seed=1)
            baseline=next(k for k,r in entries.items() if r['base'])
            row=ballot({k:[4]*5 for k in entries})
            critic.save(path/'vote.json',row)
            self.assertNotIn('selection.scene',str(critic.read(pack/'review'/'form.json')))
            verdict=critic.settle(pack,[path/'vote.json'],path/'chosen')
            self.assertEqual(verdict['chosen'],baseline)
            self.assertEqual(target.with_suffix('.pdf').read_bytes(),(path/'chosen/Figure.pdf').read_bytes())
            (pack/'review/A-640.png').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'Proof'):critic.settle(pack,[path/'vote.json'],path/'changed')
    def test_rotation_cancels_last_position_bias(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);target=path/'Figure.html';pack=path/'rotate'
            subprocess.run([sys.executable,str(ROOT/'studio/build.py'),str(ROOT/'assets/selection.scene.json'),'--plans',
                str(ROOT/'assets/selection.plans.json'),'--out',str(target),'--proof'],check=True,capture_output=True)
            entries=critic.pack([target],pack,ROOT/'assets/selection.example.txt',True,seed=2,rotate=True)
            baseline=next(k for k,r in entries.items() if r['base'])
            info=critic.read(pack/'private/seal.json')
            for key in entries:
                self.assertEqual(set(entries),{r[key] for r in info['rotation'].values()})
            books=[pack/'readers'/str(i) for i in (1,2,3)]
            for home in books:
                critic.save(home/'vote.json',ballot(dict(A=[3]*5,B=[4]*5,C=[5]*5)))
            verdict=critic.settle(pack,[],path/'chosen')
            self.assertEqual(verdict['chosen'],baseline)
            self.assertEqual(verdict['positionMeans'],dict(A=3,B=4,C=5))
            self.assertEqual({t['weighted'] for t in verdict['assessments'].values()},{4.0})
            # A genuinely better proposal wins after remapping the anonymous slots.
            best=next(k for k in entries if k!=baseline)
            for j,home in enumerate(books,1):
                table=info['rotation'][str(j)]
                vote=ballot({key:[5 if table[key]==best else 4]*5 for key in entries})
                (home/'vote.json').write_text(json.dumps(vote))
            verdict=critic.settle(pack,[],path/'improved')
            self.assertEqual(verdict['chosen'],best)
            self.assertEqual(critic.sha((path/'improved/Figure.pdf').read_bytes()),entries[best]['pdf'])
            with self.assertRaisesRegex(ValueError,'Each reader'):
                critic.settle(pack,[books[0]/'vote.json'],path/'partial')
            (books[1]/'review/B-1550.png').write_bytes(b'altered image')
            with self.assertRaisesRegex(ValueError,'Rotated proof'):
                critic.settle(pack,[],path/'reuse')
    def test_rotation_cannot_override_with_one_extreme_ballot(self):
        votes=[ballot(dict(A=[4]*5,B=[4]*5)),ballot(dict(A=[2]*5,B=[5]*5))]
        self.assertEqual(critic.decide(votes,'A',rotate=True)['chosen'],'A')
        votes[1]['A']['blocking']=True
        self.assertEqual(critic.decide(votes,'A',rotate=True)['chosen'],'B')
    def test_preservation_hints(self):
        r=dict(prompt='test',items=[dict(key='s1',preserve=['fill','fill','size']),dict(key='r1',preserve=['fill'])])
        one=codex_bridge.clean_request(r)['items']
        self.assertEqual(one[0]['preserve'],['fill','size']);self.assertNotIn('preserve',one[1])
        r['items'][0]['preserve']=['free text']
        with self.assertRaises(codex_bridge.RequestError):codex_bridge.clean_request(r)
if __name__=='__main__':unittest.main()
