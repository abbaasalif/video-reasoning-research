"""Post-hoc stationary-object sanity check with perfect localization and appearance."""
from tracker import *
from pathlib import Path
import csv

def run():
    net=Affinity();m=np.eye(2,3,dtype='f')
    b=np.float32([[80,65,14,13]])
    d=np.linspace(.2,.8,48,dtype='f').reshape(1,-1)
    sample=(b,d,m)
    results=[]
    for start in (1,2,5,15,35):
        for gap in (.02,.0333,.0667,.10,.12,.30,.59,.61,1.,2.,3.84,5.,7.99,8.01):
            journal=Journal(net)
            for j in range(start):journal.update(j,j,.1*j,sample)
            assert len(journal.tracks[0])==start, (start,journal.tracks[0][-1])
            end=.1*(start-1)+gap
            journal.update(start,start,end,sample)
            alive=int(journal.tracks[0][-1][0]==start)
            results.append(dict(prior_observations=start,gap_seconds=gap,initial_ID_preserved=alive,rule='matched' if alive else 'expired' if gap>8 or start==1 and gap>.6 else 'declined'))
    with open('probe.csv','w',newline='')as f:
        w=csv.DictWriter(f,list(results[0]));w.writeheader();w.writerows(results)
    for n in (1,2,5,15,35):print(n,[x['gap_seconds']for x in results if x['prior_observations']==n and x['initial_ID_preserved']])
if __name__=='__main__':run()


