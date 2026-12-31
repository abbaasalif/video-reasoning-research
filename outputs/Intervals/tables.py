from score import *
def table(cols,lines):
    def row(items):return '| '+' | '.join(map(str,items))+' |\n'
    fields=cols.split('|')
    return row(fields)+row(['---']*len(fields))+''.join(row(r) for r in lines)+'\n'
def format_scores(rs,field):
    return table(field+'|n|Direct|Point|Interval|Tracked|Search|Point retry|Tracked retry|Search retry',[[r['subset'] if field=='Split' else names.get(r['tag'],'Pooled')]+[r[z] for z in 'n direct focus extent persist semantic retry_focus retry_persist retry_semantic'.split()] for r in rs])
z=read('search_scores')
s="""# Results by model

Numbers are counts correct. Point uses the earlier shared reference position. Interval expands around it. Tracked adds persistent boxes. Search is the exploratory SigLIP2 pass. Retry uses the named method only after a direct nonanswer, including invalid replies. [Protocol](README.md) · [Primary contrasts](real_scores_effects.csv) · [Search contrasts](search_scores_effects.csv).

"""
for k,title in [('all','All natural-video questions'),('original','Original questions'),('authored','Paired questions'),('both','Both directions correct on one video')]:
    s+='## '+title+'\n\n'+format_scores([x for x in z if x['subset']==k],'Model')
s+='## Dataset and direction\n\n'+format_scores([x for x in z if x['tag']=='all' and x['subset']!='both'],'Split')
a=read('real_scores_effects')+read('search_scores_effects')
s+='## Paired changes in percentage points\n\nEach 95% interval resamples video IDs 5,000 times with replacement. The models stay fixed.\n\n'
s+=table('Subset|Method|Compared with|Wins|Losses|Change|95% interval',[[x['subset'],x['arm'],x['base'],x['wins'],x['losses'],x['change'],x['low']+' to '+x['high']] for x in a if x['tag']=='all' and x['subset'] in ('all','original','authored')])
s+='## Hidden-shot experiment\n\nEach model answers 32 visible and 32 unknowable questions. Both requires one right answer and one justified abstention on the same timeline. The visibility rule forces E only for a missing requested tile. The separate pixel solver knows the grid layout and scores 64/64. It runs once.\n\n'
q=read('gap_scores')
d={(x['tag'],x['subset']):x for x in q}
s+=table('Checkpoint|Direct visible|Direct unknown|Direct both|Hint visible|Hint unknown|Hint both|Guarded both',[[names.get(t,'Pooled')]+[d[t,k][arm] for arm in ['direct','assisted'] for k in ('visible','unknown','both')]+[d[t,'both']['guarded']] for t in dict.fromkeys(r['tag'] for r in q)])
s+='## Motion verification\n\nEach tier contains 24 trials, from 12 schedules and their reversals. The independent pixel program scored 24/24 on each tier. Verify requires the final model response to contain two correct letters. Invalid counts include empty responses.\n\n'
s+=table('Model|Tier|Verify|Invalid|Both versions / 12',[[names[x['tag']],x['tier'],x['verify'],x['invalid'],x['both']] for x in read('motion_scores')])
s+='## Interval quality\n\nInside counts a predicted center within a marked interval. The overlap column is the mean temporal intersection over union. The last column averages the absolute errors of the start and end times in seconds. The first two annotations use different eligible event counts because absence was allowed.\n\n'
s+=table('Annotation|Method|Events|Inside|Overlap|Overlap ≥ 0.5|Endpoint error (s)',[[x[c] for c in ['source','method','n','inside','tiou','over50','seconds']] for x in read('timing_summary')])
s+='## Endpoint coverage\n\n'+table('Checkpoint|Primary|Follow-up|Primary error',[[r['name'],r['completed'],len(data('followup/'+r['tag'])),r['error'] or '—'] for r in read('coverage')])
Path('Tables.md').write_text(s,'utf8')

