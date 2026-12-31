"""Oracle-only in-memory cases to test scoring machinery. Never writes model predictions."""
from score import *
from references import metrics,refs
import unittest
class Decode(unittest.TestCase):
    def test_tie(self):
        self.assertEqual(winner([1.,1.,-1.],['K','M','X'],False),'K')
        self.assertEqual(winner([1.,1.,-1.],['K','M','X'],True),'M')
    def test_reference(self):
        entries=load('allocation.json');sel=load('selected.json')
        for r in entries[:3]+entries[-3:]:
            selected=sel[r['id']]
            fields=[metrics(selected,r['frames'],b)for b in (0,1)]
            for mode,m,o in set(x[:3]for x in schedule()):
                names,pair,t,ref=refs(r,fields,mode,m,o)
                known={'field':m,'operator':o,'input1':names[pair[0]]['id'],'input2':names[pair[1]]['id']}
                obs={}
                for index,stage in enumerate(STAGES):
                    _,options=prompt(r,mode,m,o,stage)
                    fmt='id'if stage=='recipe'else stage.split('_')[-1]
                    token=known[stage] if stage in known else ('X'if ref=='TIE'else names[ref][fmt])
                    obs[stage]=dict(slot=index,options=options,logits=[float(k==token)for k in options],choice=token,top_text=token,tokens=1)
                d,out,_=outcome(r,selected,(mode,m,o),obs)
                self.assertTrue(all(out.values()))
                obs['input2']=obs['input1'].copy()
                d,out,_=outcome(r,selected,(mode,m,o),obs)
                self.assertFalse(out['program']);self.assertFalse(out['args'])
                self.assertTrue(out['fix_pair']);self.assertEqual(d['binding'],'duplicate')
if __name__=='__main__':unittest.main()
