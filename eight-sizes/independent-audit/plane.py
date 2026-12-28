"""Independent schedules and direct square placement. Cutoffs return possible."""
from functools import cache
from math import gcd

def schedule(q,s,n,lines):
    effort=0
    @cache
    def step(t,left,old):
        nonlocal effort
        if t==q:return not any(left)
        effort+=1
        if effort>20000:return True
        live=tuple(map(sum,old))
        for line in lines:
            starts=tuple(a-b for a,b in zip(line,live))
            if any(not 0<=x<=z or x and t+w>q for x,z,w in zip(starts,left,s)):continue
            queues=tuple((v+(x,))[1:] if len(v)==w-1 else v+(x,) for v,x,w in zip(old,starts,s))
            if step(t+1,tuple(b-x for b,x in zip(left,starts)),queues):return True
        return False
    ans=step(0,n,((),)*len(s))
    step.cache_clear()
    return ans

@cache
def place(q,tiles):
    g=gcd(q,*(s for s,n in tiles))
    q//=g
    side=[s//g for s,n in tiles]
    left=[n for s,n in tiles]
    h=[0]*q
    effort=0
    def dfs(rem):
        nonlocal effort
        if rem==0:return True
        effort+=1
        if effort>10000:return True
        y=min(h);x=h.index(y);r=x
        while r<q and h[r]==y:r+=1
        avail=1
        for a,n in zip(side,left):
            for _ in range(n):avail|=avail<<a
        if not (avail>>(r-x))&1 or any(not (avail>>(q-z))&1 for z in set(h)):return False
        for i,a in enumerate(side):
            if left[i] and a<=r-x and y+a<=q:
                left[i]-=1;h[x:x+a]=[y+a]*a
                if dfs(rem-1):return True
                left[i]+=1;h[x:x+a]=[y]*a
        return False
    return dfs(sum(left))
