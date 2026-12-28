#!/usr/bin/env python3
from collections import Counter
from functools import lru_cache
import sys
def load(file):
    for line in open(file):
        t=list(map(int,line.split()))
        yield t[0],tuple(t[1::2]),tuple(t[2::2])
def sections(q,s,n,d):
    sizes=[v**d for v in s]
    def walk(k,left,used,out):
        if k==len(sizes)-1:
            count,r=divmod(left,sizes[k])
            if not r and count<=n[k] and count+used<=(q//s[k])**d:
                yield out+(count,)
            return
        for c in range(1+min((q//s[k])**d-used,n[k],left//sizes[k])):
            yield from walk(k+1,left-c*sizes[k],used+c,out+(c,))
    yield from walk(0,q**d,0,())
def aggregate(q,s,n,opts):
    if not opts:return False
    for i,ls in enumerate(zip(*opts)):
        if not q*min(ls)<=s[i]*n[i]<=q*max(ls):return False
        for b in (q//s[i],(q+s[i]-1)//s[i]):
            if b*min(ls)>n[i] or b*max(ls)<n[i]:return False
    return True
def stack(q,s,n,opts):
    if not aggregate(q,s,n,opts):return False
    @lru_cache(None)
    def step(t,left,ongoing):
        if t==q:return not any(left) and not ongoing
        active=[0]*len(s)
        for e,j,c in ongoing:active[j]+=c
        for v in opts:
            diff=tuple(a-b for a,b in zip(v,active))
            if any(h<0 or h>c or (h and t+w>q) for h,c,w in zip(diff,left,s)):continue
            updated=sorted(ongoing+tuple((t+s[j],j,h) for j,h in enumerate(diff) if h))
            mind=updated[0][0]
            if step(mind,tuple(c-h for c,h in zip(left,diff)),tuple(u for u in updated if u[0]>mind)):return True
        return False
    res=step(0,n,())
    step.cache_clear()
    return res
def test(q,s,n):
    planes=list(sections(q,s,n,2))
    if not aggregate(q,s,n,planes):return 0
    lineopts=list(sections(q,s,n,1))
    planes=[v for v in planes if aggregate(q,s,v,[w for w in lineopts if all(i<=j for i,j in zip(w,v))])]
    if not aggregate(q,s,n,planes):return 1
    planes=[v for v in planes if stack(q,s,v,[w for w in lineopts if all(i<=j for i,j in zip(w,v))])]
    if not aggregate(q,s,n,planes):return 2
    if not stack(q,s,n,planes):return 3
    return 4
if __name__=="__main__":
    counts=Counter()
    for x in load(sys.argv[1]):
        level=test(*x)
        counts[len(x[1]),level]+=1
        if level==4:print(x,flush=True)
    print(counts)