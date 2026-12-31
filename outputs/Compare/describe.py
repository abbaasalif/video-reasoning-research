from score import *
def csvrows(f):
    with open(f+'.csv',encoding='utf-8-sig') as fs:return list(csv.DictReader(fs))
def lookup(f,*key):
    return {tuple(row[x] for x in key):row for row in csvrows(f)}
rows=json.loads(Path('viewer.json').read_text())
scoremap=lookup('summary','model','arm');cmp=lookup('paired','model','base','new')
b=lookup('bias','model','arm')
ts=[t for t in tags if (t,'direct') in scoremap]
lab=dict(zip(arms,['Direct','Tools only','Memory + adaptive','Self-evolving']))
def shots(g,a):return scoremap[g,a]
def S(g,a,metric='correct'):return int(shots(g,a)[metric])
def count(g,a):return str(S(g,a))+'/'+str(S(g,a,'n'))
def rate(g,a):return count(g,a)+' ('+shots(g,a)['rate']+'%)'
def line(xs):return '| '+' | '.join(map(str,xs))+' |'
def tbl(headers,body):
    return '\n'.join([line(headers),line(['---']*len(headers))]+[line(row) for row in body])
def diff(a,b):return cmp['all',a,b]
def comparison(a,base='direct'):
    x=diff(base,a)
    return [lab[base]+' → '+lab[a],x['rescued'],x['regressed'],x['unchanged'],x['delta_pp'],x['low_pp']+' to '+x['high_pp']]
def stats():
    s=['# Does visual memory help track the hidden cup?',
    'This comparison contains **%s final answers** from %s checkpoints on 12 shell games, with four conditions per clip. Models chose two operations in every assisted trial. The same questions and option order were used across all four conditions.'%(len(rows),len(ts)),
    '## Results',
    tbl(['Group']+[lab[a] for a in arms],[[g.capitalize()]+[rate(g,a) for a in arms] for g in ['all','hosted','open'] if (g,'direct') in scoremap]),
    'A model always selecting Right would score 6/12 on this panel. Always selecting letter A scores 5/12. Uniform random selection has expected accuracy 4/12. Equal weighting of the three true spatial positions gives '+', '.join(lab[a].lower()+' '+b['all',a]['position_balanced_pct']+'%' for a in arms)+'.',
    '## Every checkpoint',
    tbl(['Checkpoint','Direct','Tools','Memory','Evolved','Fixed vs direct','Regressed','Selected instructions'],[[names[t]]+[S(t,a) for a in arms]+[cmp[t,'direct','evolve'][k] for k in ('rescued','regressed')]+[json.loads(Path('decisions',t+'.json').read_text())['selected']['trial']] for t in ts]),
    'Each score is out of 12. Base means that no instruction change met the calibration threshold. The sampler still tested candidate policies on each clip. Track emphasizes continuity and reverse verification. Compose adds guidance to recover from a lost track.',
    '## Does a gain survive the choice of clips?',
    tbl(['Subset','Answers per condition']+list(lab.values()),[[name,(6 if metric!='other_ten' else 10)*len(ts)]+[S('all',a,metric) for a in arms] for name,metric in [('Real hands and cups','real'),('Rotating table','rotation'),('Exclude both earlier workbench demos','other_ten')]]),
    tbl(['Paired comparison','Fixed','Regressed','Same correctness','Net points','95% interval, points'],[comparison(a) for a in arms[1:]]+[comparison('memory','tools'),comparison('evolve','memory')]),
    'Intervals resample the 12 whole clips, holding the models fixed. They are descriptive and cannot account for shared selection effects or model randomness. The same correctness category includes wrong answers changed to another wrong option. These runs do not establish an improvement in general temporal reasoning.',
    '## How the tools failed',
    tbl(['Condition','Avg. distinct frames shown','Same time window twice','Tracks lost / selected','Final invalid'],[[lab[a],shots('all',a)['mean_seen'],S('all',a,'duplicate'),str(S('all',a,'lost'))+'/'+str(S('all',a,'flow')),S('all',a,'invalid')] for a in arms[1:]]),
    'The precomputed action bank has 72 possible flow tracks across the test clips. '+flowtext()+'. A cycle check measures motion consistency, which cannot guarantee identity. The fixed region can include multiple objects or a background edge. No independent identity labels exist between the first and last frames.',
    'The memory condition automatically retrieves anchors. A failed track can save a short, unhelpful sequence or replay the same observation. Choosing the same temporal window twice gives identical pixels. These diagnostics overlap and are observational. A hard clip can cause both a tracking loss and an incorrect answer.',
    '## Persistent errors by model',
    'R denotes real footage and S denotes a synthetic rotating table. The number is the last two digits of the clip ID. An always-wrong item was missed in all four conditions. The action pair refers to the most common evolved tool choices.',
    tbl(['Checkpoint','Always wrong','Evolved misses','Frequent evolved actions','Most common evolved prediction'],[[names[r['model']],r['always_wrong'],r['evolve_wrong'],b[r['model'],'evolve']['most_actions']+' × '+b[r['model'],'evolve']['times_actions'],b[r['model'],'evolve']['most_position']+' × '+b[r['model'],'evolve']['times_position']] for r in csvrows('changes')]),
    'Actions A/B/C are left, middle and right region tracking. The first action tracks forward and the second backward. D/E/F inspect the first, middle or last temporal third. See [all changes](changes.csv) for the exact fixes and regressions.',
    '## What the evolution loop changed',
    'Relative to fixed adaptive sampling, the evolved sampler changed the 12-frame overview on '+str(sum(r['indices']['adaptive']!=r['indices']['evolve'] for r in cases.values() if r['split']=='test'))+' of 12 clips. '+str(sum(json.loads(Path('decisions',t+'.json').read_text())['selected']['trial']!='base' for t in ts))+' of '+str(len(ts))+' checkpoints adopted new instructions. The proxy scores visual coverage, completed tracks and repetition without the answer key. It has no direct signal for which cup is correct.',
    'For '+diff('memory','evolve')['same_inputs']+' pairs the memory and evolved final requests had exactly the same prompt and images. The answer changed on '+diff('memory','evolve')['changed_same_inputs']+' of those pairs. Such changes cannot be credited to improved evidence.',
    '## Audit notes',
    'This is a constrained experiment using model-selected OpenCV branches. Extra visual inputs, decision calls, memory and instructions vary across arms. We did not test unrestricted Python, handwritten edits, native video streams, retraining or before/after questions. All clips appeared in earlier evaluations. The workbench demos were R01 and S47. The calibration examples S01 and R02 are disjoint from all 12 scored clips.',
    'The first parser rejected some longer responses. We recovered explicit choices for Claude Sonnet 4.6 and Gemini 3.5 Flash Lite before scoring. Changed requests triggered 40 and 76 fresh calls respectively. A subsequent audit identified a standalone F followed by an explanation. It changed the Gemini Flash Lite baseline calibration score from -1.01665 to -0.175. Tracking guidance scored -0.15835 and no longer cleared the 0.05 gain threshold. We replayed all 36 affected requests. Flash Lite scored 6/12 instead of 3/12 in evolution. This correction happened after preliminary scoring. The primary result uses the explicit action. Both runs are retained because a single parsing decision affected the overall ranking. Eight Gemini Neon final calls returned no text at the token limit. One retry with the identical prompt and images and a larger output allowance recovered all eight. In chronological order these Neon retries raised the hosted self-evolving score from 26 to 27 out of 72. The additional Flash Lite parser repair brought it to 30/72. The alternative panel total without the last repair is three correct answers lower. No change was selected according to answer correctness.',
    'Open [Study.html](Study.html) to view the exact images and prompts. The [methods](README.md), [failed trials](failures.csv), [position confusion tables](positions.csv), [tool diagnostics](diagnostics.csv), [policy decisions](probes.csv) and [paired changes](paired.csv) are saved alongside this report.']
    return s
cases=json.loads(Path('cases.json').read_text())
def flowtext():
    flags=Counter(o['flag'] for r in cases.values() if r['split']=='test' for o in r['actions'].values())
    return '%s stopped early, %s reached the opposite endpoint with a review warning and %s passed every segment check'%(flags['lost'],flags['review'],flags['cycle consistent'])
if __name__=='__main__':
    s=stats()
    if Path('interpretation.md').exists():s.insert(1,Path('interpretation.md').read_text(encoding='utf-8-sig').strip())
    s.insert(-4,Path('examples.md').read_text(encoding='utf-8-sig').strip())
    Path('Findings.md').write_text('\n\n'.join(s)+'\n',encoding='utf8')


