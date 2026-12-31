from score import *
def check():
    d=load('boundary.json');out=[]
    for k,b in bank.items():
        l=labels[k];q=l['original'];m=l['metadata']
        assert l['source'] not in d['prior_ids']
        assert l['cut']==-1 and m['is_cup_game']==0
        assert b['sha'] not in d['previous'].values()
        assert l['answer']=='ABC'[q['answer_id']] and q['options']==l['choices']
        assert q['question']+'\n\n'+'\n'.join('('+x+') '+y for x,y in zip('ABC',q['options']))==l['question']
        out.append(dict(id=k,source=l['source'],question_id=q['id'],tag=l['family'],camera=l['camera'],file=b['file'],sha256=b['sha'],frames=b['n'],expected_frames=m['num_frames'],fps=b['fps'],duration=b['duration'],timing=b['timing'],archive='https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip',member='videos/'+l['source']+'.mp4',license='https://creativecommons.org/licenses/by/4.0/',credit='Perception Test, Patraucean et al., Google DeepMind',changes='Renamed. Derived views resized, time-stamped, tiled. Separate diagnostic overlays.'))
    assert len(set(x['sha256']for x in out))==48
    dump('sources',out)
    req=verify_run()
    print('Verified',len(req),'jobs. Frame-count mismatches',[(x['id'],x['frames'],x['expected_frames'])for x in out if x['frames']!=x['expected_frames']])
if __name__=='__main__':check()

