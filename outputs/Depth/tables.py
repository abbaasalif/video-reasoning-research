from score import *
def md(header,rows):
    return '\n'.join('| '+' | '.join(map(str,v))+' |' for v in [header,['---']+['---:']*(len(header)-1),*rows])
def make():
    s={(r['tag'],r['subset']):r for r in read('scores')}
    e={(r['tag'],r['test']):r for r in read('effects')}
    b={(r['tag'],r['task']):r for r in read('budget')}
    t={(r['tag'],r['subset']):r for r in read('stress_scores')}
    seq=[tag for tag in names if (tag,'live') in t]
    pct=lambda tag,k:f"{float(s[tag,k]['percent']):.1f}%"
    val=lambda tag,k:s[tag,k]['correct']
    cmp=lambda tag,k,col:e[tag,k][col]
    def delta(tag,k):
        x=e[tag,k];return f"{float(x['delta_pp']):+.1f} [{float(x['low']):+.1f}, {float(x['high']):+.1f}]"
    body=['# Where each model failed',
        '[Findings](Findings.md) · [Inspect actual trials](Study.html) · [Methods](README.md) · [All responses by ID](all_trials.csv)',
        'These tables use the first recorded response except in columns marked retry. All rates include invalid responses as errors. Each checkpoint had the same questions. Hosted models could generate explanations and open models had one-letter decoding. The order follows the model list.',
        '## Main scores','The 480 main questions give equal weight to ten operations. In the short and long columns each model has 240 trials. The scale column is long minus short in percentage points with a 95% paired scenario bootstrap interval. Both the targets and the reasoning depth can change with scale.',
        md(['Checkpoint','Correct / 480','Overall','32 rows','96 rows','Scale change','Invalid'],[[names[tag],val(tag,'primary'),pct(tag,'primary'),pct(tag,'32'),pct(tag,'96'),delta(tag,'scale'),s[tag,'primary']['invalid']] for tag in seq]),
        '## Operations','Each count is out of 48. Joint requires finding events and following a key. Same means two plausible references lead to the same final owner. Ambiguous requires choosing undetermined.',
        md(['Checkpoint','Lookup','Before','After','Between','Overlap','Owner','Nested','Joint','Same','Ambiguous'],[[names[tag]]+[val(tag,k) for k in core] for tag in seq]),
        '## Deciding when to abstain','Every same-answer item is answerable. A false abstention selects undetermined. Invalid replies are different from abstentions. Both candidate senders either match or differ on exactly half of each set.',
        md(['Checkpoint','Same correct / 48','False abstentions / 48','Ambiguous correct / 48','Same sender, same answer / 24','Different senders, same answer / 24'],[[names[tag],val(tag,'invariant'),s[tag,'invariant']['abstentions'],val(tag,'ambiguous'),val(tag,'invariant_same'),val(tag,'invariant_different')] for tag in seq]),
        '## Paired changes in the log','The first three counts concern identity pairs with one exchange partner changed. The correct answer always changes. The suffix test keeps the same before and after questions, targets and choices while adding 64 irrelevant later rows. Each column has 48 trials or pairs per model.',
        md(['Checkpoint','Edited correct','Both owners right','Repeated answer','Original short','With suffix','Suffix change (pp)'],[[names[tag],val(tag,'edit'),cmp(tag,'identity_edit','both_correct'),cmp(tag,'identity_edit','same_prediction'),cmp(tag,'suffix','base'),cmp(tag,'suffix','comparison'),delta(tag,'suffix')] for tag in seq]),
        '## Event and ownership assistance','Each column repeats the same 48 joint questions. Times supplies the two selected time intervals, owners provides a state snapshot after each swap, and both supplies both aids. Fixed and lost compare both aids with the unaided log.',
        md(['Checkpoint','Unaided','Times','Owners','Both','Fixed','Lost','Both change (pp)'],[[names[tag]]+[val(tag,k) for k in ['joint','times','states','both']]+[cmp(tag,'joint_both','fixed'),cmp(tag,'joint_both','lost'),delta(tag,'joint_both')] for tag in seq]),
        '## Exploratory 192-row follow-up','All counts are out of 24. Tie and near use distinct-sender overlaps with a tie or a one-unit margin. Active measures each sender’s active time. Live accumulates points under changing key ownership. Blocks supplies four verified subtotals. Retry replaces only token-limited responses. A missing answer is scored as incorrect, and invalid outputs are also reported separately.',
        md(['Checkpoint','Tie','Near','Active','Active retry','Live','Invalid live','Live retry','Invalid retry','Blocks'],[[names[tag]]+[t[tag,k]['correct'] for k in ['tie','near','union']]+[b[tag,'union']['longer'],t[tag,'live']['correct'],b[tag,'live']['invalid'],b[tag,'live']['longer'],b[tag,'live']['invalid_after'],t[tag,'blocks']['correct']] for tag in seq]),
        '## Response budgets','The numbers below are mean reported output tokens per task on hosted models, including reported thinking tokens where applicable. Final uses the recorded retry in place of a cutoff. Total counts both attempts. Providers use different tokenizers and output accounting.',
        md(['Checkpoint','Live first','Live final','Live total','With subtotals'],[[names[tag]]+[next(x['mean_output_per_task'] for x in read('token_use') if x['tag']==tag and x['kind']==k and x['protocol']==p) for k,p in [('live','first'),('live','final_responses'),('live','total_including_retries'),('blocks','first')]] for tag in seq if tag in list(names)[:6]]),
        'The [effects table](effects.csv) reports paired changes. The [failure file](failures.csv) gives every miss, including invalid responses. The [overlap traces](overlaps.csv) list the intersection lengths in rank order. The [tracking traces](tracks.csv) show the verified keys and ownership transitions for joint items.']
    Path('Tables.md').write_text('\n\n'.join(body)+'\n',encoding='utf8')
if __name__=='__main__':make()
