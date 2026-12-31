from score import *
def table(h,body):
    return '\n| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+''.join('| '+' | '.join(str(a)for a in v)+' |\n'for v in body)
def title(s):return {'book':'Page turns','packing_order':'Packing','hockey':'Hockey','tighten_untighten':'Tightening','block_counting':'Blocks','make_coffee':'Coffee'}.get(s,models.get(s,s.capitalize()))
def report():
    s=rows('scores');p=rows('paired');q=rows('objectives');omit=rows('omissions')
    idx={(r['model'],r['family'],r['method']):r for r in s}
    pair={(r['model'],r['family'],r['baseline']):r for r in p}
    def perf(m,f):
        a=[idx[m,f,u]for u in arms];b=pair[m,f,'raw']
        return [a[0]['n']]+[r['correct']for r in a]+[b['gained'],b['lost'],b['delta'],b['low']+' to '+b['high']]
    keys=['all','hosted','open']+tags
    head=['N','Uniform','Raw','Initial','Trained','Gains','Losses','Δ pp','95% interval']
    body=['# Results by task and model','[Main findings](Findings.md) · [Evidence](Study.html) · [Methods](Methods.md) · [Reproduction](README.md)',
    'The four method columns count correct answers. N is the number of answers per method. Gains, losses and percentage point differences compare trained with raw unless another baseline is specified. Each checkpoint saw the same 24 clips. The sample contains 24 video IDs, not 288 independent video questions.',
    '## Models',table(['Model']+head,[[title(m),*perf(m,'all')]for m in keys]),
    '## Held-out families',table(['Activity']+head,[[title(f),*perf('all',f)]for f in families]),
    'Intervals use 20,000 percentile bootstrap draws with seed 701. We resampled the four videos with replacement within each activity while carrying all paired outputs together. Intervals condition on these six families and checkpoints. Small samples and the absence of replicated model calls limit interpretation. No adjustment for multiple comparisons was applied.',
    '## Comparison with each control',
    table(['Group','Trained vs','Gained','Lost','Δ pp','95% interval'],[[r['model'],r['baseline'],r['gained'],r['lost'],r['delta'],r['low']+' to '+r['high']]for r in p if r['family']=='all'and r['model']in keys[:3]]),
    '## Influence of individual activities','Each row removes one family from scoring. The weights and predictions remain fixed. Each row retains 240 paired outputs.',
    table(['Omitted','Uniform','Raw','Initial','Trained','Trained − raw, pp'],[[title(x['omitted']),*[x[a]for a in arms],x['delta_pp']]for x in rows('excluded')if x['group']=='all']),
    '## Every video',
    table(['ID','Family','Answer','Uniform','Raw','Initial','Trained','Gains','Losses','Raw overlap','Trained gap (s)'],[[x['clip'],title(x['family']),x['answer'],*[x[a]for a in arms],x['gains'],x['losses'],x['overlap_raw'],x['gap_s']]for x in rows('clips')]),
    'Raw overlap is the number of common frame indices in the raw and trained sheets. Gap is the longest time between consecutive trained observations. All twelve predictions per method are in the [viewer](Study.html). The [error log](failures.csv) contains every incorrect or invalid response.',
    '## Output stability',
    table(['Group','N','Same across four','Changed vs raw','A','B','C','D'],[[title(x['group']),x['n'],x['same'],x['changed_raw'],*[x[c]for c in 'ABCD']]for x in rows('stability')]),
    'Same across four counts identical valid letters. A through D count the trained outputs. Stable answers can reflect either sufficient information in multiple sheets or insensitivity to the visual change. We did not run an unrelated-video control.',
    table(['Group','Method','N','Correct','Invalid','Alternative parse correct'],[[r['model'],r['method'],r['n'],r['correct'],r['invalid'],r['audit']]for r in s if r['family']=='all'and r['model']in keys[:3]]),
    'Invalid answers count as errors. The secondary parser checks explicit choices and option text. Hosted outputs were parsed from free provider text. The six open checkpoints constrained decoding to a legal letter. The GPU was a Colab L4 with Torch 2.14.1+cu130 and Transformers 5.24.1. Qwen4 used llama.cpp build 13681 and Q4_K_M. Muse used NF4 with the original vision input projection restored. See [usage.csv](usage.csv) for response metadata.',
    '## Local objectives','These are averages of per-clip means on valid tracks, using optical flow to define the targets. Lower is better for loss. Match is top-one correspondence accuracy, where higher is better. Position loss is mean absolute error per axis in units of sixteen pixels with clipped targets. Identity uses contrastive cross entropy. Temporal loss adds patch and position residual errors. Memory uses mean squared utility error.',
    table(['Set','Signal','Initial','Trained'],[[title(x['group']),x['task'],x['initial'],x['learned']]for x in q if x['group']in ['simulation','VSTAT']]),
    '### Does the highest-ranked memory help?',
    table(['Set','Lookup','Normalized gain','Improved texture %'],[[x['domain'],x['method'],x['benefit'],round(100*float(x['helps']),1)]for x in rows('lookup_summary')]),
    'Mean color is a simple visual control. Oracle takes the best available candidate with hindsight. Every query has at least two valid past patches. Negative gain indicates worse average reconstruction than predicting zero texture.',
    '### Removing one signal at a time','This diagnostic reuses trained weights and drops one priority signal before optimizing the time samples. It measures the number of stored frames replaced across 24 videos, out of 288 slots. There were no extra model calls.',
    table(['Omitted signal','Slots replaced','Videos affected'],[[t,sum(int(x['changed'])for x in omit if x['domain']=='VSTAT'and x['task']==t),sum(int(x['changed'])>0 for x in omit if x['domain']=='VSTAT'and x['task']==t)]for t in ['permanence','identity','temporal','physics','memory']]),
    '## Independent physical probes','Motion errors use Euclidean distance on the 192 × 128 image plane given exact past center positions. Hidden means the future center lies behind the shutter. Clear means it does not. Repeated observations within a clip are dependent.',
    table(['Steps','Target','Examples','Stationary','Velocity','Initial','Trained'],[list(x.values())for x in rows('motion_summary')]),
    '### Reappearance among visible centers',
    table(['Material','Events','Chance %','Nearest %','Pixels %','Initial %','Trained %'],[[name,len(data),*[round(100*np.mean([float(x[t])for x in data]),1)for t in ['chance','nearest','pixel','initial','learned']]]for name,data in [('Original',rows('reappearance')),('Recolored',rows('matched_reappearance'))]]),
    'These eight scene pairs share the same trajectories. Object shapes, heights, shadows and other context remain informative even when the base colors are the same.',
    '### Sampling interval on VSTAT','Exploratory matched starting point probe. These use optical flow as reference on the common valid subset. Means give each video equal weight. The error columns are pixels.',
    table(['Rate','Steps','Matched sites','Mean seconds','Stationary','Velocity','Trained'],[list(x.values())for x in rows('stride_summary')]),
    '## Model by activity']
    for t in tags:
        body+=['### '+models[t],table(['Family','Uniform / 4','Raw / 4','Initial / 4','Trained / 4'],[[title(f),*[idx[t,f,a]['correct']for a in arms]]for f in families])]
    Path('Tables.md').write_text('\n\n'.join(body),encoding='utf8')
if __name__=='__main__':report()
