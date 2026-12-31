"""Use explicit temporal comparisons only when the two matches bracket the reference event."""
def decide(slots,direction):
    a,b,p=(slots[w] for w in ('A','B','pivot'))
    if None in (a,b,p) or not min(a,b)<p<max(a,b):return None
    return 'A' if (a<p)==(direction=='before') else 'B'
