"""Positioned cost checks for the last high families."""
from high import *
from pinned import starts
from functools import lru_cache
@lru_cache(None)
def mins(i,Q):
    counts,q=starts(i)
    assert Q%q==0
    return [Counter({x*(Q//q):v for x,v in c.items()}) for c in counts if not any(t<c for t in counts)]
def process(q):
 z=set()
 for s in pending(f'hi{q}-pend.txt'):
    K,Q,i,h,u,P,W=parse(s)
    assert i==16
    for c in mins(i,Q):
        if any(x not in W for x in c-u):continue
        x=u|c
        if rangebound(K,Q,i,h,x,P,W)<10:continue
        z.update(split(K,Q,i,h,x,P,W))
 print(q,len(z),Counter(47-sum(parse(t)[4].values())for t in z))
 with open(f'joined{q}.txt','w')as f:
    for a in sorted(z):print(a,file=f)
for q in [120,80]:process(q)
