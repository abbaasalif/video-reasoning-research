"""Small deterministic executor. No question, video, reference answers or trial indices are inputs."""
import math
INVALID='INVALID'
TIE='X'
def compare(table,column,operation,left,right):
    """Return the winning ID, X for equal numeric values or INVALID for malformed queries."""
    if operation not in ('min','max')or left==right or any(i not in table for i in (left,right)):
        return INVALID
    values=[table[i].get(column)for i in (left,right)]
    if any(type(n)not in (int,float)or not math.isfinite(n)for n in values):
        return INVALID
    if values[0]==values[1]:return TIE
    return (left,right)[values.index((min if operation=='min'else max)(values))]
def report(result,codebook,encoding):
    if result in (INVALID,TIE):return result
    return codebook.get(result,{}).get(encoding,INVALID)
