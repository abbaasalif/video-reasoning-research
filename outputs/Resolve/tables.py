from analysis_run import *
def table(columns,rows):
    f=lambda r:'| '+' | '.join(str(x).replace('|','/').replace('\n',' ')for x in r)+' |'
    return '\n'.join([f(columns),f(['---']*len(columns))]+[f(row)for row in rows])
def pct(x,y):
    return '–'if not int(y)else '%.1f%%'%(100*int(x)/int(y))
def point(x):return '%+.2f'%float(x)
def report():
    names2={'initial':'Overview',**dict(zip(arms,names))}
    model={'all':'All complete',**titles}
    acc=csvrows('accuracy');con=csvrows('contrasts')
    inventory=csvrows('inventory');ev=csvrows('evidence');beh=csvrows('behavior')
    audit=csvrows('audit');it=csvrows('items');tr=csvrows('trials')
    labels=['all']+tags
    doc=[]
    def section(t):doc.append(t)
    section('# Results on fresh recordings')
    section('Open the [viewer](Study.html) to inspect the actual inputs. Read the [findings](Findings.md) for interpretation. The score counts invalid answers as incorrect. No incomplete model contributes to a method average.')
    section('## Accuracy by reader')
    section(table(['Reader','Answers']+list(names2.values()),[[model[r['model']],r['total']]+[pct(r[k],r['total'])for k in groups]for r in acc]))
    section('Overview uses eight frames. All six other columns use 16. [Raw counts](accuracy.csv) · [Per-answer data](trials.csv)')
    section('## Paired changes')
    section('A win means that the test method repaired an error. A loss means it replaced a correct answer with an error. Intervals resample whole recordings. Effects are percentage points.')
    section(table(['Test','Control','Wins','Losses','Difference','95% interval'],[[names2[r['test']],names2[r['control']],r['wins'],r['losses'],point(r['delta']),point(r['low'])+' to '+point(r['high'])]for r in con if r['model']=='all']))
    for control in ['uniform','coverage','swap']:
        section('### Interactive gain versus '+names2[control].lower())
        section(table(['Reader','Wins','Losses','Difference','95% interval'],[[model[r['model']],r['wins'],r['losses'],point(r['delta']),point(r['low'])+' to '+point(r['high'])]for r in con if r['control']==control and r['test']=='active']))
    section('[All paired comparisons](contrasts.csv)')
    section('## Did new observations settle disagreements?')
    section('A question counts as disputed if no more than two thirds of the valid initial votes chose the most common answer. These groups use the same readers for grouping and evaluation. A lower vote entropy means more agreement. Readers can agree on a wrong answer.')
    gs={'all':'All questions','disagree':'Disputed','agree':'Other','local':'Shared local interval','uncovered':'Local interval missed by overview'}
    rows=[]
    for g,title in gs.items():
        sub={'all':it,'disagree':[r for r in it if int(r['disagree'])],'agree':[r for r in it if not int(r['disagree'])],'local':[r for r in it if int(r['local'])],'uncovered':[r for r in it if int(r['local'])and not int(r['anchor_hit'])]}[g]
        if sub:rows.append([title,len(sub)]+[pct(sum(int(r[k])for r in sub),len(sub)*len(tags))for k in groups])
    section(table(['Group','Questions']+list(names2.values()),rows))
    section(table(['Measure']+list(names2.values()),[['Mean vote entropy in bits']+['%.3f'%np.mean([float(i[a+'_bits']) for i in it if i[a+'_bits']])for a in groups],['All readers correct']+[sum(int(i[a])==len(tags)for i in it)for a in groups],['No reader correct']+[sum(not int(i[a])for i in it)for a in groups]]))
    section('[Votes, questions and accuracy](items.csv)')
    section('## Evidence coverage')
    count=Counter(i['agreement']for i in audit)
    section('Reviewers were '+titles[audit[0]['first_reader']]+' and '+titles[audit[0]['second_reader']]+'. They independently saw the question, options and 48 time steps. The counts below refer to questions. A shared local interval requires overlapping proposed spans. Disjoint spans can reflect alternative evidence. Mixed includes different kinds of judgments.')
    section(table(['Shared local','Disjoint','Both global','Both unclear','Mixed','Both missing'],[[count[k]for k in ['local','disjoint','global','unclear','mixed','missing']]]))
    section('Local hits use the intersection. An added hit means the overview missed that interval and a later sheet included it. Action coverage uses all published action intervals, independently of question relevance. Each question and reader counts once for every interval on the recording. Short actions last less than a second.')
    section(table(['Method','Local hits','Added hits','All actions','Short actions'],[[names2[r['arm']],r['covered']+' / '+r['local'],r['new'],pct(r['action_hits'],r['actions']),pct(r['short_hits'],r['short'])]for r in ev if r['model']=='all'and r['group']=='all']))
    section('[Blinded annotations](audit.csv) · [Published intervals](actions.csv) · [Coverage and accuracy](evidence.csv)')
    section('### Where did retrieval miss the interval?')
    section('Use only shared intervals missed by the eight overview frames. Count one path per reader and question. An index miss means the dense index never reached the interval. A window miss means neither chosen action could have reached it using that step’s allowed frames. A selection miss means at least one eligible frame existed but the returned frames missed it. These categories describe the observed path. A different first pick could also change the second request. Cropping is ignored here.')
    section(table(['Method','Paths','Index misses','Window misses','Selection misses','Hits','Correct on hits','Correct on misses'],[[names2[r['arm']],r['n'],r['index_miss'],r['window_miss'],r['within_window_miss'],r['found'],r['correct_when_found'],r['correct_when_missed']]for r in csvrows('opportunity_summary')if r['reader']=='all']))
    section('[Individual paths](opportunities.csv) · [By model](opportunity_summary.csv)')
    section('## Does the menu change the decision?')
    section('First three percentages use only valid first-action triples. Repeat measures agreement with an identical menu. Same location and same letter compare the original and relabeled menu. Because every label changes, those last two outcomes are mutually exclusive. The other columns use every question. Partner match requires all three sheets to be byte-identical.')
    section(table(['Reader','Valid','Repeat','Same location','Same letter','Partner match','Detail requested'],[[model[r['model']],r['valid']]+[pct(r[k],r['valid'])for k in ['repeat_same','meaning_same','letter_same']]+[pct(r[k],r['n'])for k in ['identical_partner','region']]for r in beh]))
    section('[Route checks](diagnostics.csv) · [Per-model behavior](behavior.csv) · [Choices by physical action](requests_by_action.csv) · [Answer changes on identical or different images](sensitivity.csv)')
    section('## Completion and missing outcomes')
    section(table(['Planned model','Calls / 832','Finals / 384','Invalid plans','Invalid finals','Last error if incomplete'],[[r['reader'],r['calls'],r['finals'],r['invalid_plan'],r['invalid_final'],r['last_error']]for r in inventory]))
    section('Reader logs contain first responses. A rejected API call is not an incorrect prediction. [Inventory](inventory.csv) · [All recorded decisions](decisions.csv)')
    n=len(planned)*64
    partial=csvrows('incomplete')if Path('incomplete.csv').is_file()else[]
    if partial:
        section('### Partial evidence from incomplete readers')
        section('Counts include only observed responses. A partial set can have a different question mix. Overview scores use eight frames. They are excluded from the pooled comparison. [Available answers](incomplete.csv)')
        missed=[]
        for t in planned:
            if t in tags or not records(Path('runs',t+'.jsonl')):continue
            log=records(Path('runs',t+'.jsonl'))
            rows={(r['id'],r['arm']):r for r in log}
            paired=[k for k in load('questions.json')if all((k,b) in rows and parse(rows[k,b]) for b in ['plan','repeat','permplan'])]
            ini=[r for r in partial if r['model']==t and r['arm']=='initial']
            matched=lambda a:sum(choice(rows,k,'plan')==choice(rows,k,a)for k in paired)
            missed.append([titles[t],str(sum(int(r['ok'])for r in ini))+' / '+str(len(ini)),len(paired),matched('repeat'),matched('permplan'),sum(r['phase']==3 for r in log)])
        section(table(['Model','Correct / overview','Valid action triples','Same on repeat','Same when relabeled','Final answers'],missed))
    def bound(a):
        observed=[int(r['ok'])for r in tr+partial if r['arm']==a]
        return sum(observed),sum(observed)+n-len(observed)
    if len(tags)<len(planned):
        l,u=bound('active')
        section('For all 12 planned readers, allowing every missing answer to be either right or wrong gives these bounds. These are limits from missing data, separate from the sampling intervals above.')
        section(table(['Comparison','Lowest possible change','Highest possible change'],[['Interactive gain vs '+names2[b],point(100*(l-bound(b)[1])/n),point(100*(u-bound(b)[0])/n)] for b in ['uniform','coverage','swap']]))
    usage=[]
    for t in tags:
        log=records(Path('runs',t+'.jsonl'))
        for g in ['planning','initial','final']:
            rows=[r for r in log if ('initial'if r['arm']=='initial'else'final'if r['phase']==3 else'planning')==g]
            def tokens(r,which):
                u=r.get('usage',r)
                return u.get(which+'_tokens',u.get('promptTokenCount'if which=='input'else'candidatesTokenCount',0))or 0
            usage.append(dict(reader=t,stage=g,calls=len(rows),input_tokens=sum(tokens(r,'input')for r in rows),output_tokens=sum(tokens(r,'output')for r in rows)))
    write('usage',usage)
    section('Input and output tokens are [reported by stage](usage.csv). Provider token definitions vary. Gemini candidate counts exclude hidden thinking. Open model timings can be for a batch. The table excludes failed attempts, probes, and reviewer calls.')
    Path('Tables.md').write_text('\n\n'.join(doc),encoding='utf8')
if __name__=='__main__':report()
