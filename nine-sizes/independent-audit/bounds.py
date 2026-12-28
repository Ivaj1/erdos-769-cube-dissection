"""Forward dynamic program on scale and uncharged stock, independent of integrated.py."""
from sys import argv
from pathlib import Path
from collections import defaultdict
from functools import cache
from math import gcd
if not __debug__:raise RuntimeError("Assertions required")
folder,previous,tri=map(Path,argv[1:4])
def rows(p):
    return [tuple(map(int,s.split()))for s in p.read_text().splitlines()]
data=rows(tri)
keys=sorted({(r[0],r[2::2])for r in data})
assert len(data)==138 and len(keys)==18
ceiling=[37,37,37,35,35,33,32,32,32,32]
def covered(b,t):return b<=len(ceiling) and t<=ceiling[b-1]
heights={}
for m,f,h in rows(previous/'ceilings.txt'):heights[m,f]=min(heights.get((m,f),99),h)
lines={(m,f):h for m,f,h in rows(previous/'dual.txt')}
def possible(m,f,t):
    h=max(-(-m*m//t),heights.get((m,f),99),lines.get((m,f),99))
    if m**3>t*t or h*h>t:return False
    if h*h>=m and (t-h*h)**2*(h-1)<h*(m-h)**3:return False
    return (m,t)!=(9,27) or f==3
patterns=[(4,2,8,1),(6,3,17,2),(7,4,22,2),(8,4,30,2),(8,5,30,3),(9,3,27,1)]
small=rows(folder/'exact.txt')
assert len(small)==51 and {(len(x)-4,x[2]) for x in small}<={(m,f)for m,f,t,w in patterns}|{(8,2),(10,4)}
@cache
def later(b,t):
    if t<16:return set()
    if covered(b,t):
        return {(len(y),f,len(set(y)))for _,c,f,cost,*y in small if c<=b and cost<=t*10000 and possible(len(y),f,t)}
    assert t<=30
    if t==30:assert b<=12
    if t==29:assert b<=15
    result={(m,f,d)for m,f,l,d in patterns if l<=t}
    if t>=29:
        result.update((8,2,len(set(y)))for _,c,f,cost,*y in rows(folder/'best8.txt')if c<=b and cost<=t*10000)
    return result
def first(q,area,s,n,t):
    idx=keys.index((q,s))
    assert covered(q-min(s),t)
    for mask,c,f,cost,*y in small:
        m=len(y)
        if c>q-min(s) or cost>10000*t or not possible(m,f,t):continue
        if q<=6 and not(mask>>idx&1):continue
        if max(y)>f*(q-max(s)):continue
        if sum(x*x for x in y)>f*f*(q*q-area):continue
        tiles=y+[v*f for v,a in zip(s,n)for _ in range(a)]
        if sum(x**3 for x in tiles)>(q*f)**3:continue
        if any(sum(u>=v for u in tiles)>(q*f//v)**3 for v in set(tiles)):continue
        yield m,f,len(set(y))
def compute(K,smaller):
    limits=defaultdict(int)
    for q,r in smaller.items():limits[2*q]=r+1
    for row in data:
        q,area=row[:2];s=row[2::2];n=row[3::2]
        if q==2 or sum(n)>K:continue
        T=K-sum(n);j=len(s);H=q-max(s);b=q-min(s)
        missing=len(set(range(1,H+1))-set(s))
        limits[q]=max(limits[q],j+min(missing,T))
        if T<16:continue
        # dp[t][u] is an upper count of labels on scale q*u with t slots
        # still uncharged. Every transition decreases t strictly.
        dp=[{}for _ in range(T+1)]
        dp[T][1]=j
        def save(u,k):
            available=u**3*(q**3-sum(a*x**3 for a,x in zip(n,s)))
            omit={x*u for x in s}
            bound=j
            for a in range(1,H*u+1):
                if bound==k:break
                if a in omit:continue
                available-=a**3
                if available<0:break
                bound+=1
            limits[q*u]=max(limits[q*u],bound)
        for t in range(T,15,-1):
            for u,top in dp[t].items():
                choices=set(first(q,area,s,n,t)) if u==1 else later(u*b,t)
                for m,f,d in choices:
                    maxnew=H*u*(f-1)+(missing if u==1 else 0)
                    for left in range(t-m+1):
                        k=top+min(maxnew,d+(t-left-m))
                        # Only a TERMINAL factor three forces at least twenty
                        # active pieces, with at most two active sizes at equality.
                        if f!=3 or t>=20:
                            stop=min(top+2,k)if f==3 and t==20 and u!=1 else k
                            save(u*f,stop)
                        if left>=16:
                            dp[left][u*f]=max(dp[left].get(u*f,0),k)
    print('pieces',K,'grids',len(limits),'max grid',max(limits),'max sizes',max(limits.values()))
    return limits
ans={}
for k in range(19,48,7):ans=compute(k,ans)
assert set(ans)<={q for q, in rows(previous/'strong.txt')}
assert ans==dict(rows(folder/'integrated.txt'))
assert len(ans)==65 and sum(v>=9 for v in ans.values())==52
smallest={q for q,n in ans.items()if n>=10 and q<27}
assert smallest=={20,21,22,24}
out={q:n for q,n in ans.items() if n>=10 and q not in smallest}
assert out==dict(rows(folder/'remaining-high.txt'))
pairs=sorted((q,n)for q,top in out.items() for n in range(10,top+1))
assert len(out)==46 and len(pairs)==616 and min(out)==27 and max(out)==512 and max(out.values())==28
assert sorted(q for q,t in out.items() if t==28)==[90,96,108,120]
print('after low grids',len(out),'pairs',len(pairs),'r = 28',sorted(q for q,n in pairs if n==28))
print('counts by minimum r',[(j,sum(t>=j for t in out.values()))for j in range(10,29)])
