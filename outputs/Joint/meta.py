from frames import *
sys.path.insert(0,str(base/'deps'))
import duckdb
d=duckdb.read_parquet(str(base/'test-00000-of-00001.parquet'))
rows=[dict(zip(d.columns,r))for r in d.fetchall()]
print(len(rows),rows[:2],rows[-1])
dump('all.json',rows)
