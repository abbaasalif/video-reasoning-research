from benchmark import *
import csv,math
def save(file,rows):
    with open(file+'.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def parse(out,k):
    pat=r'[A-Z]{8}' if k in ('code','word') else r'\d+,\d+'
    for line in [out]+out.splitlines()[::-1]:
        if re.fullmatch(pat,norm(line)):return norm(line)
    return '?'
