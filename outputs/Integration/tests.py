"""Fast deterministic smoke tests. No network or private dataset required."""
from integrate import *
from ordering import locate
from grounded import position_prompt
from score import parse
from focus import location
import unittest
class Restore(unittest.TestCase):
    def test_strips(self):
        for axis in [0,1]:
            img=np.random.default_rng(123).integers(50,245,(60,84,3),dtype=np.uint8)
            f=[]
            for j in range(5):
                mask=np.indices(img.shape[:2])[1-axis]%5==j
                f.append(np.where(mask[:,:,None],img,0).astype(np.uint8))
            out,tr=restore(f,range(5),2)
            self.assertTrue(np.array_equal(img,out))
            self.assertEqual(tr['axis'],['vertical','horizontal'][axis])
    def test_nearest(self):
        im=np.zeros((60,80,3),np.uint8)
        a=im.copy();b=im.copy();c=im.copy()
        a[:,::2]=80;b[:,1::2]=150;c[:,::2]=220
        out,_=restore([a,b,c],[0,1,2],1)
        self.assertTrue((out[:,::2]==80).all())
        self.assertTrue((out[:,1::2]==150).all())
    def test_no_change(self):
        img=np.full((40,60,3),170,np.uint8)
        self.assertTrue(np.array_equal(restore([img,img],[0,1],0)[0],img))
    def test_comparison(self):
        images=[encode(np.random.default_rng(j).integers(50,240,(64,64,3),dtype=np.uint8)) for j in range(4)]
        refs=[images[1],images[3]]
        self.assertEqual(locate(refs+images),('A',2,4))
        self.assertEqual(locate(refs+images[::-1]),('B',3,1))
        self.assertEqual(locate([images[0]]*5)[0],'?')
        self.assertIn('Position of reference B = 8',position_prompt(2,8))
    def test_format(self):
        for text,target in [('**C**','C'),('A. cat','A'),('guess\nF','F'),('A or B','?'),('','?')]:self.assertEqual(parse(text),target)
        self.assertIsNone(location('9'))
if __name__=='__main__':unittest.main()
