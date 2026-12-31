"""Print the final measurements from scored, matched records. No inference."""
from diagnostics import *
def write():
    rows=csvrows('summary'); pairs=csvrows('paired'); inspect=csvrows('inspection')
    rr={(r['model'],r['family'],r['method']):r for r in rows}
    ii={(r['model'],r['base'],r['new']):r for r in pairs}
    pers={r['subset']:r for r in csvrows('persistence')}
    usage=csvrows('usage')
    available=[t for t in tags if (t,'all','blind')in rr]
    titles=['Blind','Direct','Adaptive','Uniform 36','Python','Tools','Memory','Evolved']
    title=dict(zip(arms,titles))
    doc=[]
    def p(s):doc.append(s+'\n')
    def table(columns,lines):
        out=['| '+' | '.join(map(str,x))+' |' for x in [columns,['---']+['---:']*(len(columns)-1),*lines]]
        assert all(x.count('|')==len(columns)+1 for x in out)
        p('\n'.join(out))
    p('# Measured results across held-out families')
    p('Read [the interpretation](Findings.md), [study protocol](protocol.md) or [interactive evidence](Study.html). Each model answered the same 24 four-option questions, four per family. All changes compare matched model and video pairs. Invalid output counts as an error in the primary scores.')
    p('## Conditions')
    p('Each row includes one final answer for each model and clip. The audit column includes extra explicit choices recovered with a second parser. Frames are the average number of distinct source indices marked on the final sheets. Total input tokens sum all turns of the arm, using the token counts in the logs. They are a rough indicator of input size across different tokenizers and pricing schemes.')
    lines=[]
    for a in arms:
        r=rr['all','all',a]
        u=[s for s in usage if s['method']==a]
        lines.append([title[a],r['correct']+'/'+r['n'],f"{float(r['pct']):.1f}%",r['invalid'],r['audit_correct'],r['distinct_times'],sum(int(v['calls']) for v in u),f"{sum(int(v['input_tokens'])for v in u):,}"])
    table(['Condition','Correct','Accuracy','Invalid','Audit correct','Frames','Calls','Input tokens'],lines)
    p('Development adds 12 calls per model. Blind sees only the question and options. Direct and adaptive use 12 panels. Python can return a second sheet. Uniform 36, Tools, Memory and Evolved have 36 final panels. Tools and memory conditions also consume earlier inspection turns.')
    p('## Paired changes')
    for cohort,nm in [('all','All models'),('hosted','Hosted'),('open','Open weights')]:
        if cohort not in pers or not int(pers[cohort]['n']):continue
        p('### '+nm)
        lines=[]
        for a,b in [('direct','evolve'),('direct','memory'),('direct','dense'),('direct','adaptive'),('direct','python'),('direct','tools'),('dense','tools'),('dense','memory'),('dense','evolve'),('tools','memory'),('memory','evolve'),('blind','direct'),('blind','evolve')]:
            s=ii[cohort,a,b]
            vals=[float(x['pp'])for x in csvrows('leave_one_out')if x['base']==a and x['new']==b and x['model']==cohort]
            lines.append([title[a]+' → '+title[b],s['fixed'],s['broke'],s['pp'],s['lo']+' to '+s['hi'],f'{min(vals):.1f} to {max(vals):.1f}',s['sensitivity_pp'],s['valid_pp']])
        table(['From → to','Fixed','Lost','Δ pp','95% range','Omit one','Audit Δ','Both valid Δ'],lines)
    p('Δ is the change in percentage points. The 95% range uses 20,000 bootstrap draws of six whole families, sampled with replacement, keeping their model and clip pairings intact. Omit one gives the range across six leave-one-family-out estimates. Both valid restricts the comparison to pairs with two parseable answers and can introduce selection bias. These small-sample summaries do not cover model selection, pretraining exposure, multiple testing or variability across repeated generations.')
    p('## Correct answers by checkpoint')
    def scores(m,f):
        return [int(rr[m,f,a]['correct']) for a in arms]
    table(['Model',*titles,'Out of','Fixed','Lost'],[[models.get(t,t.capitalize()),*scores(t,'all'),rr[t,'all','direct']['n'],ii[t,'direct','evolve']['fixed'],ii[t,'direct','evolve']['broke']]for t in available+['hosted','open','all'] if(t,'all','blind')in rr])
    p('Fixed and lost compare Evolved to Direct. A single clip changes a model’s overall result by 4.17 percentage points. See [all model and family combinations](summary.csv) before interpreting differences as rankings.')
    p('## Correct answers by family')
    for group in ['all','hosted','open']:
        if (group,'all','direct') not in rr:continue
        p('### '+{'all':'All checkpoints','hosted':'Hosted','open':'Open weights'}[group])
        table(['Family',*titles,'Out of','All missed'],[[family_names[f],*scores(group,f),rr[group,f,'direct']['n'],sum(int(r['all_seven_missed'])for r in csvrows('cross_method') if r['family']==f and group in ('all',r['group']))] for f in fams])
    p('All missed counts model and clip pairs with zero correct answers across the seven visual conditions. This includes invalid replies. Different models may miss the same clip.')
    p('## Persistent failures and prior agreement')
    table(['Model','All 7 miss','All 7 valid misses','Same wrong 7×','Both memory miss','36 beats both','Both beat 36','Evolved repeats blind error'],[[models.get(t,t.capitalize()),*[pers[t][k] for k in ['all_seven_missed','all_seven_valid_misses','same_wrong_visual','both_memory_missed','uniform_beats_both','both_beat_uniform','same_wrong_as_blind']]] for t in available+['all']])
    p('“Both” refers to fixed and evolved memory on the same model and clip. Agreement with a wrong blind answer is observable. The available responses cannot establish whether a model ignored the video.')
    p('## What the models did')
    probe={r['model']:r['practice']for r in csvrows('calibration') if r['selected']=='1'}
    lines=[]
    for t in available:
        py=rr[t,'all','python'];m=rr[t,'all','memory'];e=rr[t,'all','evolve']
        lines.append([models[t],probe[t],py['executed'],m['revised'],e['revised'],m['fallback'],e['fallback'],max('ABCD',key=lambda c:int(e[c]))+' × '+str(max(int(e[c])for c in 'ABCD'))])
    table(['Checkpoint','Guidance','Code ran','Memory edits','Evolved edits','Memory defaults','Evolved defaults','Most common Evolved choice'],lines)
    p('Edits count questions with at least one revised record. Defaults count unparsed intermediate decisions. The development proxy can improve even when answers worsen. Each letter is correct six times in the test set. Ties for the most common answer use the first letter.')
    p('### Program and inspection behavior')
    table(['Condition','Observed subset','Trials','Correct','Fixed','Lost','Mean indices','Mean max gap (s)'],[[title[r['method']],r['subset'],r['n'],r['correct'],r['fixed'],r['broke'],r['distinct_indices'],r['mean_largest_gap']]for r in inspect if r['group']=='all'])
    p('Subgroups are descriptive. Failed programs still leave the overview visible. Retained means no revision, including Tools where no edit is available. Fallback takes precedence over revision here. The gap metric measures the largest interval between indexed frames including clip boundaries. Neither gap nor index count measures whether decisive evidence was available.')
    p('### Program variety')
    table(['Checkpoint','Ran','Unique','Example exactly','Example anywhere','Explicit cv2 calls¹','Most frequent count'],[[models[r['model']],*[r[k]for k in ['ran','unique_executions','exact_example','contains_example','explicit_cv2','frequency']]]for r in csvrows('repertoire')])
    p('¹ Counts programs containing an explicit cv2 operation. Wrapper functions like motion and gray also use OpenCV. These counts cover executed programs only. The example is the supplied crop expression. The “anywhere” column includes exact matches and wrappers. Unique counts compare normalized syntax with whitespace removed. See [the most frequent program for each model](repertoire.csv).')
    p('### Inspection menu')
    ac={(r['model'],r['method']):r for r in csvrows('action_counts')if r['family']=='all'}
    table(['Action','Tools','Memory','Evolved'],[[c+' · '+desc,*[ac['all',a][c]for a in arms[5:]]]for c,desc in catalog.items()])
    p('Both inspection slots count. For every raw response, including formatting errors and rejected code, see [the viewer](Study.html). Decisions and data can be reconstructed using the [reproduction guide](README.md).')
    Path('Tables.md').write_text('\n'.join(doc),encoding='utf8')
if __name__=='__main__':write()

