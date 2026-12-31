"""Per-model tables, diagnostic comparisons and coverage."""
from score import *
import csv
def table(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
def md(headers,body):
    def line(a):return '| '+' | '.join(map(str,a))+' |\n'
    return line(headers.split('|'))+line(['---']*len(headers.split('|')))+''.join(line(r) for r in body)+'\n'
r=table('control_decisions')
assert set(fresh)=={x['model'] for x in r}
arms='direct focus strict retry hybrid recheck forced force_focus'.split()
groups=group(r,'model')
groups['all']=r
def sub(rs,kind):return [x for x in rs if kind=='all' or kind in [x['origin'],x['source'],x['relation']] or kind in (x['origin']+' '+x['relation'],x['origin']+' '+x['source'])]
label=dict(names,all='Pooled')
def scores(kind):
    return md('Checkpoint|n|Direct|Focus|Strict|Retry|Hybrid|Recheck|Guess|Focus guess',([label[k],len(z)]+[hits(z,a) for a in arms] for k,v in groups.items() for z in [sub(v,kind)]))
out="""# Counts and controls

Direct, Focus and Strict are standalone conditions. Retry, Recheck, Guess and Focus guess keep any substantive direct answer, using new evidence or instructions only when the initial reply was unusable or declined to answer. Guess removes the abstention option. Hybrid also uses unambiguous timestamp overrides on the paired questions. See [protocol](README.md).

## Original questions

"""+scores('original')+"## Authored direction pairs, question level\n\n"+scores('authored')+"## Both directions correct on the same video\n\n"
out+=md('Checkpoint|n|Direct|Focus|Strict|Retry|Hybrid|Recheck|Guess|Focus guess',([label[k],len(z)//2]+[hits(matched(z,a),'arm') for a in arms] for k,v in groups.items() for z in [sub(v,'authored')]))
out+='## Before, after and source breakdown\n\n'
splits=['all','before','after','NExT-QA','Video-MME']+[s+' '+k for s in ['original','authored'] for k in ('before','after','NExT-QA','Video-MME')]
out+=md('Split|n|Direct|Focus|Strict|Retry|Hybrid|Recheck|Guess|Focus guess',([s,len(z)]+[hits(z,a) for a in arms] for s in splits for z in [sub(r,s)]))
cmp=[]
for s in ['all','original','authored','before','after','original before','original after','authored before','authored after','NExT-QA','Video-MME']:
    z=sub(r,s)
    for a,b in [('hybrid','direct'),('focus','direct'),('retry','recheck'),('force_focus','forced'),('hybrid','forced'),('hybrid','retry'),('forced','direct')]:
        lo,hi=interval(z,a,b)
        cmp.append(dict(split=s,method=a,base=b,n=len(z),hits=hits(z,a),ref=hits(z,b),gain=sum(x[a]==x['target']!=x[b] for x in z),loss=sum(x[b]==x['target']!=x[a] for x in z),pp=round(100*(hits(z,a)-hits(z,b))/len(z),2),low=lo,high=hi))
csvout('contrasts',cmp)
out+='## Paired changes\n\nWhole-clip bootstrap intervals are in percentage points. The two guess conditions are secondary checks.\n\n'
out+=md('Set|Method|Comparison|Wins|Losses|Change|95% interval',([x['split'],x['method'],x['base'],x['gain'],x['loss'],x['pp'],str(x['low'])+' to '+str(x['high'])] for x in cmp if x['split'] in ('all','original','authored')))
out+='## Where the strict program failed\n\nCounts by question, including two uses of the same map for every matched scene. Missing target means the model assigned zero to the correct option. Some original options describe causes, so a visible event may be a poor representation.\n\n'
out+=md('Status|Original|Authored',([k]+[sum(x['reason']==k and x['origin']==o for x in table('map_audit')) for o in ['original','authored']] for k in sorted({x['reason'] for x in table('map_audit')})))
out+='## Synthetic exact pairs\n\nY, D, E, F and G are historical. D gives access to Python and OpenCV, E adds guidance, F restores the frames, and G adds the track memo. Y uses masked sheets. Verify receives the program proposal and the restored sheets with the memo. Each column counts correct two-letter answers out of 24. Invalid counts malformed verification replies, including empty output. A partial ? reply can be well formed and still miss.\n\n'
synrows=table('synthetic_results')
for tier in ['fixed','moving']:
    block=[]
    for k in fresh:
        z={v['arm']:v for v in synrows if v['model']==k and v['tier']==tier}
        assert all(int(v['n'])==24 for v in z.values())
        bad=sum(x['pred']=='--' for x in table('synthetic_decisions') if x['model']==k and x['tier']==tier and x['arm']=='verify')
        block.append([names[k]]+[z[c]['exact'] for c in ['Y','D','E','F','G','verify']]+[bad,z['verify']['both_versions']])
    out+='### '+tier.capitalize()+' gate\n\n'+md('Model|Y|D|E|F|G|Verify|Invalid|Both reversals / 12',block)
out+='## Historical replay only\n\nThese runs use saved baseline answers, with a single new Sonnet 5.6 event map per reference. Rescue fills historical nonanswers on non-why questions. Selective uses a sole eligible event on the matched questions or a unique nearest event on a nonanswer. The historical prompts and global sheets differ from the current direct arm. No endpoint is credited with generating another model’s timestamps.\n\n'
out+=md('Model|Old direct / 40|Rescue / 40|Old direct / 64|Rescue / 64|Selective / 64',([names[k],hits(sub(z,'original'),'direct'),hits(sub(z,'original'),'shared_rescue'),hits(sub(z,'authored'),'direct'),hits(sub(z,'authored'),'shared_rescue'),hits(sub(z,'authored'),'shared')] for k,z in group(replay,'model').items()))
Path('Tables.md').write_text(out,'utf8')
ext=data('long_sonnet')
if ext:
    assert all(not runs['sonnet']['verify',x['id']] for x in ext)
    print('Extended',len(ext),sum(pairparse(x['output'])==sk[x['id']]['target'] for x in ext))
for tag in ['claude','sonnet']:
    log=data('runs/'+tag)+data('controls/'+tag)+(ext if tag=='sonnet' else [])
    print(tag,len(log),sum(r['usage']['input_tokens'] for r in log),sum(r['usage']['output_tokens'] for r in log))

