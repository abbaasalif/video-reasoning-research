"""Manual screen before inference. Include likely camera footage, set aside graphics and uncertain sources."""
from frames import *
from collections import Counter
graphics=[2,20,28,30,35,36,37,38,42,53,55,73,78,90,99,107,125,137,138,141,144,151,155,157,159,190]
uncertain=[8,10,13,19,24,26,27,29,34,41,44,45,48,49,50,51,54,61,64,67,69,72,80,81,87,92,93,94,98,101,103,105,110,114,115,118,120,123,124,126,128,129,130,131,132,133,135,142,143,147,148,150,152,160,174,177,185,189,196,198]
rows=load('test.json')
s={r['video']:('graphics' if j in graphics else 'unclear' if j in uncertain else 'footage') for j,r in enumerate(rows)}
assert len(s)==204
dump('screen.json',s)
ks=load('keys.json')
print(Counter(s.values()),Counter((r['kind'],r['dim'])for r in ks.values()if s[r['video']]=='footage'))
print('pairs',len({r['video'] for r in ks.values()if r['kind']=='paired' and s[r['video']]=='footage'}))
print('duration',np.percentile([(r['n']-1)/r['fps'] for r in rows if s[r['video']]=='footage'],[0,50,100]))
