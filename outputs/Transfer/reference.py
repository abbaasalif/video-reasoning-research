"""Import historical, never pooled, controls from the previous General study."""
from score import *
def main():
    root=Path('../General')
    old=load(root/'cases.json')
    for k in labels:
        assert old[k]['uniform']['h']==bank[k]['panels']['uniform']
        assert old[k]['question']==labels[k]['question'] and old[k]['sha']==bank[k]['sha']
    subset=[{field:r[field]for field in ['model','family','clip','method','truth','prediction','correct']}for r in rows('../General/trials') if r['method'] in ['blind','direct','dense']]
    assert len(subset)==864
    assert all(labels[r['clip']]['answer']==r['truth']for r in subset)
    dump('historical',subset)
if __name__=='__main__':main()
