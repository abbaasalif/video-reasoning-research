"""Checks without reader outputs. No fabricated scores are written."""
from execute import compare,report,TIE,INVALID
from questions import alias,prompt,reverse,schedule,TRANSFORMS,METRICS,OPERATORS,FORMS
import unittest,json,itertools,math
from pathlib import Path
class Program(unittest.TestCase):
    def setUp(self):
        self.t={'F':{'arbitrary':5},'K':{'arbitrary':2},'G':{'arbitrary':2}}
    def test_non_task_column(self):
        self.assertEqual(compare(self.t,'arbitrary','min','F','K'),'K')
        self.assertEqual(compare(self.t,'arbitrary','max','F','K'),'F')
        self.assertEqual(compare(self.t,'arbitrary','max','K','G'),TIE)
    def test_bad(self):
        for args in [('none','min','K','G'),('arbitrary','min','G','G'),('arbitrary','min','K','Z'),('arbitrary','sum','F','G')]:
            self.assertEqual(compare(self.t,*args),INVALID)
        self.t['G']['arbitrary']=float('nan')
        self.assertEqual(compare(self.t,'arbitrary','min','F','G'),INVALID)
    def test_formatter(self):
        book={'K':{'row':'3','letter':'B','id':'K'}}
        self.assertEqual(report('K',book,'letter'),'B')
        self.assertEqual(report('K',book,'row'),'3')
        self.assertEqual(report(TIE,book,'id'),TIE)
        self.assertEqual(report(INVALID,book,'row'),INVALID)
class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=json.loads(Path('allocation.json').read_bytes())
    def test_forms(self):
        self.assertEqual(len(set(schedule())),656)
        for item in self.rows:
            for mode in TRANSFORMS:
                texts=[prompt(item,mode,'count','min',f)[0].rsplit('\n',1)[0]for f in FORMS]
                self.assertEqual(len(set(texts)),1)
    def test_reversal(self):
        for r in self.rows:
            x,_=alias(r,'forward');y,_=alias(r,'reverse')
            for i in range(3):
                self.assertEqual(x[i]['length'],y[i]['length'])
                self.assertEqual(x[i]['count'],y[i]['count'])
                end=r['events'][i]['spans'][-1][1]
                self.assertEqual(y[i]['start'],r['frames']-1-end)
    def test_transform(self):
        for r in self.rows:
            layout,(i,j)=alias(r,'forward')
            for mode,field in [('renamed','id'),('rows','row'),('letters','letter')]:
                other,p=alias(r,mode)
                for k in range(3):
                    self.assertEqual({q for q in layout[k]if layout[k][q]!=other[k][q]},{field}if k in (i,j)else set())
                self.assertEqual(layout[i][field],other[j][field])
            self.assertEqual(alias(r,'mentions')[1],(j,i))
    def test_known(self):
        for r in self.rows:
            for mode in TRANSFORMS+('tie','tie_reverse'):
                events,(a,b)=alias(r,mode)
                table={t['id']:{k:t[k]for k in METRICS} for t in events}
                u,v=events[a]['id'],events[b]['id']
                for f in METRICS:
                    out=[compare(table,f,o,u,v) for o in OPERATORS]
                    tied=mode.startswith('tie')and f=='count'
                    self.assertEqual(set(out),{TIE}if tied else{u,v})
                    self.assertEqual(out,[compare(table,f,o,v,u)for o in OPERATORS])
    def test_no_cue_leak(self):
        r=self.rows[0]
        for k in schedule():
            text,opts=prompt(r,*k);s=k[-1]
            self.assertEqual('supplied selection' in text,s.startswith(('given_','wrong_')))
            self.assertEqual('required calculation' in text,s=='recipe')
            self.assertEqual('verified playback log' in text,not s.startswith('visual_'))
            self.assertNotIn(r['id'],text)
if __name__=='__main__':unittest.main()
