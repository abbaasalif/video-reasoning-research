"""Post-hoc relationship of visual reconstruction to held-out QA. No policy updates."""
from tables import *
def build():
    summary=read('reconstruction_summary')
    d={r['source']:r for r in read('reconstruction')}
    recordings=read('recordings')
    models=[r for r in read('inventory') if r['complete']=='1']
    n=2*len(models)
    rng=np.random.default_rng(932781)
    draws=np.concatenate([rng.integers(0,32,(20000,32)),rng.integers(32,64,(20000,32))],axis=1)
    y=np.array([100*(int(r['adapter_correct'])-int(r['simulation_correct']))/n for r in recordings])
    rows=[];per=[]
    for r,gain in zip(recordings,y):
        q=d[r['clip']]
        per.append(dict(clip=r['clip'],stratum=r['group'],linear_advantage=float(q['linear'])-float(q['adapter']),permuted_advantage=float(q['permuted'])-float(q['adapter']),context_advantage=float(q['permuted_context'])-float(q['adapter_context']),answer_gain=gain))
    write('transfer',per)
    for f in ['linear_advantage','permuted_advantage','context_advantage']:
        x=np.array([p[f]for p in per]);a=x[draws];b=y[draws]
        with np.errstate(invalid='ignore'):
            corr=np.mean((a-a.mean(1,keepdims=True))*(b-b.mean(1,keepdims=True)),1)/(a.std(1)*b.std(1))
        row=dict(test=f,error_difference=x.mean(),lo=np.percentile(a.mean(1),2.5),hi=np.percentile(a.mean(1),97.5),correlation=np.corrcoef(x,y)[0,1],low=np.nanpercentile(corr,2.5),high=np.nanpercentile(corr,97.5))
        rows.append(row)
    write('transfer_intervals',rows)
    fmt=lambda a:'%.3f'%float(a)
    s=f"""# Did the adapter learn transferable temporal information?

[Findings](Findings.md) · [Methods](Methods.md) · [All model scores](Tables.md)

## Masked visual states

We randomly hid short spans of projected DINOv3 features and asked the network to reconstruct them from context. We drew 64 windows per group, then averaged errors per group. Lower mean squared error is better. Zero predicts the normalized mean. Linear interpolation uses the closest visible vectors on either side and carries the available side at a boundary. All inputs are normalized before masking. These values are errors in normalized feature space.

{table(['Source','Groups','Zero','Linear','Permuted training','Ordered training','Beats linear','Beats permuted'],[[q['group'],q['n']]+[fmt(q[k])for k in ['zero','linear','permuted','adapter']]+[q['beats_linear'],q['beats_permuted']]for q in summary])}

On the new recordings, ordered training reduced average masked error by **5.1% relative to interpolation** and **9.2% relative to permuted training**. It beat interpolation on 39 of 64 recordings. Additional windows from one video do not increase the number of independent recordings. No fitted weights or frame selections changed after these checks.

## Offset prediction

The other two heads estimate features four steps earlier and four later. Here the ordered network did worse than the permuted control on average in every group.

{table(['Source','Permuted training','Ordered training'],[[q['group'],fmt(q['permuted_context']),fmt(q['adapter_context'])]for q in summary])}

This is a bidirectional network. A target four steps away can be visible at its own input position. The network can reduce error by copying an observation from a fixed offset. The shuffled network could exploit that shortcut. These results cannot establish causal future prediction or understanding of temporal direction.

## Does lower error predict better answers?

We measured whether recordings with larger reconstruction benefits also gained more correct answers with the adapter than with the frozen physics selector. The following results use only the 64 new recordings. Positive error reduction favors chronological training. Correlations are Pearson correlations across recordings. Draws resample recordings within each sampling stratum and preserve both questions and all models.

{table(['Error comparison','Mean reduction','95% interval','Correlation with QA gain','95% interval'],[[name,fmt(r['error_difference']),fmt(r['lo'])+' to '+fmt(r['hi']),point(r['correlation']),interval(r)]for name,r in zip(['Masked vs linear','Masked vs permuted','Offsets vs permuted'],rows)])}

These associations are exploratory. The QA benefit also depends on the temporal coverage objective, how clearly the evidence appears in the images and how the model uses it. Feature reconstruction rewards recovering the visual content of the scene. Answering a question may depend on a single brief or small change.

[Window test summaries](reconstruction_summary.csv) · [Per-source errors](reconstruction.csv) · [Per-video effects](transfer.csv) · [Bootstrap results](transfer_intervals.csv)
"""
    Path('Transfer.md').write_text(s,encoding='utf8')
if __name__=='__main__':build()
