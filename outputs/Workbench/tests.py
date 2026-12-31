import unittest,tempfile,subprocess,shutil
from server import *
from sampling import sample,Coach,inspect_video
from trial import records
class TestWorkbench(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.folder=Path(self.tmp.name)
        p=self.folder/'patch.mp4'
        out=cv.VideoWriter(str(p),cv.VideoWriter_fourcc(*'mp4v'),24,(200,120))
        patch=np.random.default_rng(83).integers(60,250,(36,40,3),dtype='uint8')
        for j in range(48):
            im=np.zeros((120,200,3),np.uint8)
            im[24:60,20+j:60+j]=patch
            out.write(im)
        out.release()
        self.f=Film(p);self.w=Workspace(self.f,self.folder)
        self.region=[.1,.2,.3,.5]
    def tearDown(self):
        self.f.close();self.w.close();self.tmp.cleanup()
    def run_tool(self,t,**kw):
        return self.w.act(dict(tool=t,**kw))[0]['result']
    def card(self):
        return self.run_tool('remember',frame=0,label='box A',note='moving right',end=3,box=self.region)
    def test_memory(self):
        a=self.card()
        b=self.run_tool('remember',frame=10,label='other',box=[.75,.75,1,1])
        def search(**kw):return self.run_tool('recall',**kw)['cards']
        self.assertEqual(search(before=3),[])
        self.assertEqual(search(before=4,query='moving box'),[a])
        self.assertEqual(search(after=3),[b])
        self.assertEqual(search(after=10),[])
        self.assertEqual(search(near=9)[0],b)
        self.assertEqual(search(frame=0,box=self.region)[0]['card'],1)
        self.run_tool('edit',card=2,expected=2,status='rejected')
        self.assertEqual(search(),[a])
        self.assertEqual(len(search(status='rejected')),1)
        separate=Workspace(self.f,self.folder,'other')
        self.assertFalse(separate.all());separate.close()
    def test_editing(self):
        im=self.f.at(0).copy()
        a=self.card();raw=self.w.image(1)
        self.run_tool('edit',card=1,expected=1,style='mask',note='updated',evidence=1)
        with self.assertRaises(ValueError):self.run_tool('edit',card=1,expected=1)
        c=self.run_tool('edit',card=1,expected=2,fork=True)
        self.assertEqual((c['card'],c['parent'],c['status']),(3,2,'hypothesis'))
        self.run_tool('restore',card=1,expected=2,revision=1)
        self.assertEqual(self.w.head(1)['note'],a['note'])
        self.assertEqual(len(self.w.history(1)),3)
        self.assertTrue(np.array_equal(im,self.f.at(0)))
        self.assertEqual(self.f.hash,sha(self.f.path.read_bytes()))
        self.assertEqual(raw,self.w.image(1))
        self.assertEqual(self.run_tool('artifact',call=1)['replayed'],1)
    def test_cv(self):
        self.card()
        r=self.run_tool('flow',card=1,end=24)
        self.assertIsNone(r['lost_at']);self.assertAlmostEqual(r['last']['box'][0],.22,delta=.015)
        self.assertLess(r['cycle_error_px'],2)
        self.assertGreater(self.run_tool('match',card=1,start=4,end=18)['hits'][0]['correlation'],.92)
        self.assertGreater(self.run_tool('diff',frames=[0,10])['mean_abs'],0)
        self.assertTrue(self.run_tool('cv',frame=3,ops=[['blur',3],['edges',40,120],['contours']])['bounds_in_patch_px'])
        with self.assertRaises(ValueError):self.run_tool('cv',frame=0,ops=[['exec']])
        with self.assertRaises(ValueError):self.run_tool('frames',frames=[48])
    def test_sampling(self):
        self.assertEqual(self.run_tool('sample',mode='fps1')['frames'],[0,24])
        for m in ('uniform','adaptive','learned','evolve'):
            a=self.run_tool('sample',mode=m,budget=17,start=8,end=40)
            b=self.run_tool('sample',mode=m,budget=17,start=8,end=40,page=1)
            self.assertEqual(a['frames'],b['frames'])
            self.assertEqual((min(a['frames']),max(a['frames']),len(set(a['frames']))),(8,40,17))
        self.assertEqual(self.run_tool('sample')['mode'],'adaptive')
        c=Coach(self.folder/'coach');prior=c.current()
        self.assertEqual(c.history(),[])
        c.propose(inspect_video(self.f,self.folder/'scan'),10,{},True)
        with self.assertRaises(ValueError):c.commit(prior,prior)
        self.assertEqual(c.rollback(0)['prior'],prior['prior'])
        self.assertEqual(len(c.history()),2);c.close()
    def test_model_loop(self):
        from agent import run
        self.card()
        prompts=[]
        def scripted(msg,images):
            prompts.append(msg)
            if len(prompts)==1:
                self.assertIn('box A',msg)
                return dict(tool='recall',query='box A')
            self.assertTrue(images and images[-1].startswith(b'\xff\xd8'))
            if len(prompts)==2:
                return dict(tool='edit',card=1,expected=1,note='alternate')
            return dict(tool='finish',answer='unknown',confidence=.1,evidence=[2,3])
        out=run(self.f,'test','scripted',3,self.folder,'agent-test',from_desk=True,generate=scripted)
        self.assertEqual(out['final']['evidence'],[2,3])
        self.assertEqual(self.w.head(1)['note'],'moving right')
    def test_saved_metrics(self):
        rows=json.loads((ROOT/'evaluation_v2/test.json').read_text())
        for m,want in [('fps1',29),('uniform',18),('adaptive',59),('learned',87),('evolve',64)]:
            sub=[r for r in rows if r['method']==m]
            self.assertEqual(len(sub),24)
            hits=sum(any(a<=i<=b for i in r['frames']) for r in sub for a,b,*_ in r['windows'])
            self.assertEqual(hits,want)
    @unittest.skipUnless(shutil.which('node'),'Node 18+ required for UI smoke test')
    def test_ui(self):
        # Exercise real DOM handlers with lightweight browser stand-ins against disposable storage.
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            with app([ASSETS/(DEMOS[0]+'.mp4')],Path(d),0) as http:
                t=threading.Thread(target=http.serve_forever,daemon=True);t.start()
                try:subprocess.run(['node','smoke.js',str(http.server_port)],check=True,timeout=35)
                finally:http.shutdown();t.join();http.release_resources()
if __name__=='__main__':unittest.main(verbosity=2)
