from stage import digest,load
from concurrent.futures import ThreadPoolExecutor
def check_file(row):
    name,h=row
    assert digest(name)==h,name
if __name__=='__main__':
    pairs=load('manifest.json')
    with ThreadPoolExecutor(6)as pool:list(pool.map(check_file,pairs.items()))
    print(len(pairs),'verified files')
