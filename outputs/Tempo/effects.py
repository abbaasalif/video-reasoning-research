"""Generate the descriptive effect plot from the paired scoring file."""
from tables import *
from html import escape
import math
def figure():
    data={(r['model'],r['test'],r['reference']):r for r in read('paired')if r['stratum']=='all'}
    order=[('all','Frozen physics'),('hosted','Hosted only'),('open','Open weights only')]
    rows=[(t,data[k,'adapter','simulation'])for k,t in order if (k,'adapter','simulation') in data]
    rows+= [(t,data['all','adapter',k])for k,t in [('uniform','Uniform'),('raw','Raw coverage'),('permuted','Shuffled time')]]
    rows.append(('Guided physics¹',data['all','adaptguide','guided']))
    extent=max(abs(float(r[key]))for _,r in rows for key in ['low','high'])
    bound=max(4,2*math.ceil(extent/2))
    def x(val):return round(437+201*float(val)/bound,1)
    h=189+len(rows)*42
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{h}" viewBox="0 0 960 {h}" role="img"><title>Accuracy difference with chronological training. Positive values favor the adapter.</title><rect width="100%" height="100%" rx="14" fill="#edf3ee"/><g font-family="Segoe UI,Arial,sans-serif" fill="#173c39">']
    def label(a,b,t,f=16,bold=400,align='start'):
        s.append(f'<text x="{a}" y="{b}" font-size="{f}" font-weight="{bold}" text-anchor="{align}">{escape(str(t))}</text>')
    label(20,34,'Change in accuracy with the temporal adapter',24,650)
    label(20,61,'Percentage points. Positive values favor the adapter. Lines show paired 95% intervals across recordings.',16)
    for z in range(-bound,bound+1,2):
        X=x(z)
        s.append(f'<path d="M {X} 88 V {h-79}" stroke="'+('#173c39'if z==0 else '#c5d3cc')+'"/>')
        label(X,h-56,str(z)if z<=0 else '+'+str(z),14,500,'middle')
    label(20,91,'Comparison baseline',14,600)
    label(747,91,'Change',14,600,'end')
    label(939,91,'95% interval',14,600,'end')
    for i,(t,r)in enumerate(rows):
        y=117+i*42
        sub=t.endswith('only')
        label(39 if sub else 20,y+5,t,16 if sub else 17,400 if sub else 600)
        m=x(r['delta']);l=x(r['low']);b=x(r['high'])
        col='#a04524'if i==len(rows)-1 else '#52746c'if sub else '#006857'
        s.append(f'<path d="M{l} {y} H{b} M{l} {y-5}v10 M{b} {y-5}v10" stroke="{col}" stroke-width="2.5"/><circle cx="{m}" cy="{y}" r="6.5" fill="{col}"/>')
        label(747,y+5,point(r['delta']),17,650,'end');label(939,y+5,interval(r),16,400,'end')
    label(20,h-19,'¹ Both selectors use the same model request in the guided comparison. All final answers use 16 frames.',15)
    Path('effects.svg').write_text(''.join(s)+'</g></svg>',encoding='utf8')
if __name__=='__main__':figure()
