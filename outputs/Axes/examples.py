"""Index cases using fixed, interpretable conditions. No outcome is picked by hand."""
import csv
from score import save,read
def links():
    return [
        ('axis','Both axes are named correctly without any numbers','axis.image','axis.xy','both.axis.image',''),
        ('select','Both numbers are selected in both field orders','lookup.xy','lookup.yx','both.lookup.xy both.lookup.yx',''),
        ('axis_but_lookup','Both axes are named but the number lookup fails on this axis','axis.xy','lookup.xy','both.axis.xy','lookup.xy'),
        ('lookup_but_sign','Both numbers are selected but the sign probe fails','lookup.xy','sign.xy','both.lookup.xy','sign.xy'),
        ('sign_remove_gain','Removing the other field recovers the sign','sign.xy','sign.single','sign.single','sign.xy'),
        ('sign_remove_loss','Removing the other field loses the sign','sign.xy','sign.single','sign.xy','sign.single'),
        ('sign_legend','Removing the legend recovers the sign','sign.single','sign.bare','sign.bare','sign.single'),
        ('single_not_direction','The sign is correct but the direction fails for one number','sign.single','direction.single','sign.single','direction.single'),
        ('dual_not_direction','The sign and lookup are correct but direction fails for a pair','sign.xy','direction.xy','both.lookup.xy sign.xy','direction.xy'),
        ('polarity_gain','Giving the polarity word recovers direction','direction.single','direction.polarity','direction.polarity','direction.single'),
        ('polarity_loss','Giving the polarity word loses direction','direction.single','direction.polarity','direction.single','direction.polarity'),
        ('negative_definitions','Defining the negative mapping recovers direction','direction.single','direction.explicit','direction.explicit','direction.single'),
        ('direction_words','Supplying direction recovers direction copying','direction.single','direction.word','direction.word','direction.single'),
        ('direction_to_endpoint','Direction passes, but endpoints fail with the same two numbers','direction.xy','endpoint.xy','direction.xy','endpoint.xy'),
        ('copy_to_endpoint','Direction copying passes but the endpoint fails','direction.word','endpoint.word','direction.word','endpoint.word'),
        ('copy_both_to_neither','Both direction wordings pass but both opposite endpoint questions fail','direction.word','endpoint.word','word_directions','endpoint.word opposite.word'),
        ('direct_pass','Direction copying and the endpoint pass with the same word','direction.word','endpoint.word','direction.word endpoint.word',''),
        ('word_invert','The original endpoint passes but the opposite fails','endpoint.word','opposite.word','endpoint.word','opposite.word'),
        ('word_invert_pass','The original and opposite endpoint both pass','endpoint.word','opposite.word','word_endpoints',''),
        ('word_rename','Changing the choices to start and end recovers the endpoint','endpoint.word','rename.word','rename.word','endpoint.word'),
        ('word_rephrase','Rephrasing the question recovers the endpoint','endpoint.word','rephrase_end.word','rephrase_end.word','endpoint.word'),
        ('positions','Showing positions recovers the endpoint','endpoint.single','endpoint.positions','endpoint.positions','endpoint.single'),
        ('text_word','The direction word works for the endpoint only without frames','endpoint.word','endpoint.text_word','endpoint.text_word','endpoint.word'),
        ('target_flip','The direction fails after flipping just the requested sign','direction.xy','direction.xy_target','direction.xy','direction.xy_target'),
        ('other_flip','The direction fails after flipping only the other sign','direction.xy','direction.xy_other','direction.xy','direction.xy_other'),
        ('word_endpoints_all','All four endpoint formulations succeed on words','endpoint.word','opposite.word','word_all_endpoints',''),
    ]
def build():
    stages=read('stages.csv')
    assert len(stages)==320
    cases={(r['id'],r['axis'],r['task']+'.'+r['arm']):r for r in read('cases.csv')}
    out=[]
    for code,label,left,right,passed,failed in links():
        for a in 'yx':
            ids=sorted(r['id']for r in stages if r['axis']==a and
                        all(r[t]=='1'for t in passed.split())and all(r[t]=='0'for t in failed.split()))
            example=ids[0] if ids else ''
            slot=0;ref=None
            if ids:
                c,d=cases[example,a,left],cases[example,a,right]
                bad_c=[k!=v for k,v in zip(c['truth'],c['answers'])]
                bad_d=[k!=v for k,v in zip(d['truth'],d['answers'])]
                candidates=[j for j in range(4) if bad_c[j]!=bad_d[j]]or[j for j in range(4) if bad_c[j]or bad_d[j]]
                if candidates:slot=candidates[0]
                ref=(c,d)
            out.append(dict(pattern=code,axis=a,description=label,n=len(ids),denominator=160,required_passes=passed,
                            required_failures=failed,example=example,slot=slot if example else '',first=left,second=right,
                            example_first_correct=ref[0]['correct']if ref else'',example_second_correct=ref[1]['correct']if ref else'',
                            link=f'Explore.html#{example}-{a}-{left}-{right}-{slot}-8-1'if example else '',
                            recording_ids=' '.join(ids)))
    assert len(out)==2*len(links())
    save('case_notes.csv',out)
    print('Indexed',len(out),'diagnostic patterns and axes. Empty categories retained.')
if __name__=='__main__':build()
