from score import *
from collections import Counter
from PIL import Image
from io import BytesIO
def fingerprint(b):
    im=Image.open(BytesIO(b)).convert('L')
    out=[]
    for i in np.linspace(0,(im.height//128)*4-1,5).round().astype(int):
        x=(i%4)*192;y=i//4*128
        a=np.array(im.crop((x,y,x+192,y+128)).resize((32,24))).astype(float)
        def waves(n):return np.cos(np.pi*np.arange(1,10)[:,None]*(np.arange(n)+.5)/n)
        f=(waves(24)@a@waves(32).T).ravel()
        out.append(f>np.median(f))
    return np.array(out)
def check():
    zdir=Path('../../work/joint') if Path('../../work/joint/learn.zip').exists()else Path('.')
    sets=[]
    for fname,rows,extra in [('learn.zip','learn.json',[]),('exam.zip','test.json',['questions.json'])]:
        with zipfile.ZipFile(zdir/fname)as z:
            data=load(rows)
            assert set(z.namelist())=={rows,*extra}|{r['h']+'.jpg' for r in data}
            for key in [rows]+extra:assert load(key)==json.loads(z.read(key))
            bank=[]
            for r in data:
                b=z.read(r['h']+'.jpg')
                assert H(b)==r['h']
                bank.append(fingerprint(b))
            sets.append(np.stack(bank))
    a,b=sets
    dist=(a[:,None]!=b[None]).mean((2,3))
    rev=(a[:,None]!=b[None,:,::-1]).mean((2,3))
    closest=np.minimum(dist,rev)
    learn=load('learn.json');test=load('test.json')
    assert set(r['sha']for r in test).isdisjoint(set(load('previous.json'))|set(r['sha']for r in learn))
    assert len({r['h']for r in learn+test})==400
    assert len({r['sha']for r in learn+test})==400
    assert len({r['source']for r in learn})==196
    assert Counter(r['split']for r in learn)=={'train':160,'validation':36}
    output=[]
    for k in np.argsort(closest.flatten())[:10]:
        i,j=np.unravel_index(k,closest.shape)
        output.append(dict(source=learn[i]['source'],video=test[j]['video'],difference=round(float(closest[i,j]),5)))
    dump('audit.json',dict(comparisons=int(closest.size),checked_files=len(load('previous.json')),closest=output))
    print('original and reverse distances checked',closest.size,output[:2])
if __name__=='__main__':check()
