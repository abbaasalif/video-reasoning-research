"""Render the paired recording bootstrap results using the saved numbers."""
from tables import *
from html import escape
def figure():
    data=[r for r in read('paired')if r['model']=='all' and r['reference']=='uniform']
    order=['simulation','real','guided','reviewer','timeline']
    data=[next(r for r in data if r['test']==a)for a in order]
    w,h=960,384
    x=lambda value:413+18*float(value)
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>Paired change against uniform with 95 percent recording-level intervals</title><rect width="100%" height="100%" rx="14" fill="#eef3ef"/><g font-family="Segoe UI,Arial,sans-serif" fill="#173c39">']
    def label(a,b,t,f=16,bold=400,align='start'):
        s.append(f'<text x="{a}" y="{b}" font-size="{f}" font-weight="{bold}" text-anchor="{align}">{escape(str(t))}</text>')
    label(20,34,'Accuracy change from uniform sampling',24,650)
    label(20,61,'Percentage points across all models. Lines show paired 95% intervals across recordings.',16)
    for z in range(-10,16,5):
        X=x(z)
        s.append(f'<path d="M {X} 86 V 322" stroke="'+('#183b39'if z==0 else '#cbd7d0')+'"/>')
        label(X,345,str(z)if z<=0 else '+'+str(z),14,500,'middle')
    label(761,90,'Change',14,600,'end')
    label(939,90,'95% interval',14,600,'end')
    for i,r in enumerate(data):
        y=117+i*46
        label(20,y+5,dict(zip(arms,names))[r['test']],17,600)
        m=x(r['delta']);l=x(r['low']);b=x(r['high'])
        assert 175<l<b<699
        col='#b24e24'if i==4 else'#036958'
        s.append(f'<path d="M{l} {y} H{b} M{l} {y-5}v10 M{b} {y-5}v10" stroke="{col}" stroke-width="2.5"/><circle cx="{m}" cy="{y}" r="6.5" fill="{col}"/>')
        label(761,y+5,point(r['delta']),17,650,'end');label(939,y+5,ci(r),16,400,'end')
    label(20,373,'Reviewer guidance uses an extra model pass. Action timelines contain published annotations.',14)
    Path('effects.svg').write_text(''.join(s)+'</g></svg>',encoding='utf8')
if __name__=='__main__':figure()
