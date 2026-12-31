"""Uniform third-view reference sheets. Does not read either pass or any system prediction."""
from dense import *
from real import inputs
def prepare():
    dest=Path('review');dest.mkdir(exist_ok=True)
    for r in records(Path('references.jsonl')):
        if not r['group'].startswith('P'):continue
        key=r['key'];a=inputs(key)
        grid=np.zeros((4*92,8*134,3),np.uint8)
        for j in range(32):
            x=j%8*134;y=j//8*92
            grid[y+16:y+92,x:x+134]=tile(a[4*j+2],134,76)
            cv.putText(grid,str(j+1),(x+3,y+13),cv.FONT_HERSHEY_SIMPLEX,.39,(255,255,255),1,cv.LINE_AA)
        (dest/(key+'.jpg')).write_bytes(encode(grid))
if __name__=='__main__':prepare()
