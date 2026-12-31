"""Build transparent performance tables from the scored responses."""
from score import *
def table(cols,rows):
    line=lambda r:'| '+' | '.join(str(c).replace('|',' / ').replace('\n',' ')for c in r)+' |'
    return '\n'.join([line(cols),line(['---']*len(cols))]+[line(x)for x in rows])
def pct(a,b):return '%.1f%%'%(100*int(a)/int(b)) if int(b)else'–'
def point(x):return '%+.2f'%float(x)
def interval(r):return point(r['low'])+' to '+point(r['high'])
def build():
    acc=read('accuracy');paired=read('paired');items=read('items')
    methods=dict(zip(arms,names));models=dict(all='All models',hosted='Hosted',open='Open weights',**titles)
    slices=read('slices');tr=read('trials');plans=read('plans');cov=read('coverage');inv=read('inventory')
    panel=[r['model']for r in inv if int(r['complete'])]
    qkeys=[q['id']for q in items]
    lookup={(r['model'],r['id'],r['arm']):r for r in tr if int(r['complete'])}
    assert len(lookup)==len(panel)*896
    # Check every paired count separately against the CSV, including identical evidence.
    allplans=[]
    for m in panel:
        pp={r['id']:r['segment']for r in plans if r['model']==m}
        assert len(pp)==128
        freq=Counter(pp.values())
        same=sum(pp[k]==pp[k[:-1]+'y']!='?'for k in qkeys[::2])
        full=records(Path('runs/'+m+'.jsonl'))
        assert len(full)==1024
        strict=sum(not parse(r)for r in full if r['arm']=='plan')
        last=sum(bool(re.fullmatch(r'\s*\**[1-8]\**\s*',r['output'].strip().split('\n')[-1]))for r in full if r['arm']=='plan'and not parse(r))
        allplans.append(dict(model=m,same_valid_segment=same,invalid=strict,invalid_ending_in_digit=last,**{'segment_'+j:freq[j]for j in '12345678'}))
    write('segments',allplans)
    for r in paired:
        ms=panel if r['model']=='all'else [m for m in panel if r['model'] in (m,'hosted'if m in tags[:6] else 'open')]
        ids=[q['id']for q in items if r['stratum']in ('all',q['stratum'])]
        a,b=r['test'],r['reference']
        pairs=[(lookup[m,k,a],lookup[m,k,b])for k in ids for m in ms]
        vals=[int(x['correct'])-int(y['correct'])for x,y in pairs]
        assert sum(x['hashes']==y['hashes']for x,y in pairs)==int(r['same_pixels'])
        assert len(vals)==int(r['n'])and vals.count(1)==int(r['wins'])and vals.count(-1)==int(r['losses'])
        assert abs(100*sum(vals)/len(vals)-float(r['delta']))<.0001
    doc=[];add=doc.append
    add('# Model results on new recordings')
    add('[Findings](Findings.md) · [Interactive evidence](Study.html) · [Per-question data](per_question.csv) · [All answers](trials.csv)')
    add('## Accuracy with 16 frames')
    add('The two guided methods use the same segment request for a model and question. All methods use 16 distinct source frames in chronological order. The evaluation gives no credit for unparseable answers.')
    add(table(['Reader','Answers']+names,[[models[r['model']],r['total']]+[pct(r[a],r['total'])for a in arms]for r in acc]))
    add('[Raw correct counts](accuracy.csv) · [Model revisions and invalid replies](inventory.csv)')
    add('## Paired changes in percentage points')
    add('Each change compares the first method with the second on the same model and question. A fix changes an error into a correct answer. A loss changes a correct answer into an error. We drew 20,000 stratified bootstrap samples of recordings. Intervals describe recording sampling for this fixed panel and training seed. Secondary contrasts have no correction for multiple comparisons.')
    add(table(['Method','Reference','Fixes','Losses','Change','95% interval','Identical inputs','Correctness flips on identical inputs'],[[methods[r['test']],methods[r['reference']],r['wins'],r['losses'],point(r['delta']),interval(r),r['same_pixels'],r['same_pixels_changed']]for r in paired if r['model']=='all'and r['stratum']=='all']))
    for a,b in [('adapter','simulation'),('adaptguide','guided')]:
        add('### '+methods[a]+' compared with '+methods[b].lower())
        add(table(['Panel','Sample','Fixes','Losses','Change','95% interval'],[[models[r['model']],r['stratum'],r['wins'],r['losses'],point(r['delta']),interval(r)]for r in paired if r['test']==a and r['reference']==b and (r['model']=='all'or r['stratum']=='all')]))
    add('[All comparisons by model and sample](paired.csv)')
    add('## Where readers fail')
    add(table(['Reader','Decisions','Both unguided methods wrong','All seven wrong','Same wrong answer throughout','Only adapter correct','All seven correct'],[[models[r['model']],r['n'],r['both_wrong'],r['all_wrong'],r['same_wrong'],r['rescued_only_by_adapter'],r['always_correct']]for r in read('failures')]))
    add('The two unguided methods here are the frozen physics selector and the chronological adapter. These are reader–question counts. Several readers can fail on the same question. [Per-question results](per_question.csv)')
    add('## Performance by question type')
    add('The two halves of the panel contain 32 recordings each. The temporal half guarantees at least one question with a temporal tag per recording. The second question can be of any type. Tags overlap, and a question can belong to several groups. Small groups are descriptive.')
    add(table(['Group','Questions']+names,[[r['group'],int(r['n'])//len(panel)]+[pct(r[a],r['n'])for a in arms]for r in slices if r['model']=='all']))
    add('## Which segment did readers ask for?')
    add(table(['Model']+list(range(1,9))+['Invalid','Same valid choice / 64 videos'],[[titles[r['model']]]+[r['segment_'+j]for j in '12345678']+[r['invalid'],r['same_valid_segment']]for r in allplans]))
    add('Planning uses a strict digit response. If parsing fails, each method falls back to its own unguided frames. Each answer still comes from a fresh request. The open checkpoints and Gemini had output constraints. Prompt compliance depends on the interface. [Raw plans](plans.csv) · [Parser audit](segments.csv)')
    add('## Published action coverage')
    add('We count a hit if any of the 16 source times falls inside an original action interval, using inclusive frame bounds. Short means at most one second. Counts repeat the published intervals for the two questions and each model. They are descriptive. The labels do not identify the evidence needed for a specific question.')
    add(table(['Method','All actions','At most one second'],[[methods[r['method']],pct(r['hits'],r['actions']),pct(r['short_hits'],r['short'])]for r in cov if r['model']=='all']))
    add('[Per-model coverage](coverage.csv) · [Trials by group](slices.csv) · [Requests and reported tokens](calls.csv)')
    Path('Tables.md').write_text('\n\n'.join(doc)+'\n',encoding='utf8')
    print(len(paired),'paired comparisons checked',len(lookup),'validated responses')
if __name__=='__main__':build()
