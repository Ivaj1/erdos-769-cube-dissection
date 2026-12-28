"""Rebuild the replacement obligations after the inventory visit limits."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from itertools import combinations
from functools import cache
if not __debug__:raise RuntimeError("assertions required")
base,ref=map(Path,sys.argv[1:])
def read(name):return [tuple(map(int,l.split()))for l in (ref/(name+'.txt')).read_text().splitlines()]
def pending(name):return [r[1:] for r in read(name+'-pend')]
def decode(row):
    k,q,i,hi,n,*xs=row
    assert k==47
    z=xs[2*n]
    U=Counter(dict(zip(xs[:2*n:2],xs[1:2*n:2])))
    a=2*n+1
    P=dict(zip(xs[a:a+2*z:2],xs[a+1:a+2*z:2]))
    W=xs[a+2*z+1:]
    assert len(U)==n and len(P)==z and len(W)==xs[a+2*z]
    return q,i,hi,U,P,W
def encode(q,i,r,U,P,W):
    return (47,q,i,r,len(U),*sum(sorted(U.items(),reverse=True),()),len(P),*sum(sorted(P.items()),()),len(W),*W)
def least(d):
    return max(n for m,n in [(1,16),(3,20),(4,22),(5,30),(6,24),(7,30),(8,26),(11,30),(12,27),(16,29),(24,30)] if d%m==0)
def labels(d,n):
    if d==2:
        n-=n%2
        return n-(6 if n<=20 else 5 if n==22 else 3 if n<=28 else 0)
    return n-(18 if n==20 else 8 if n<=23 else 6 if n==24 else 4 if n<=26 else 0)
def upper(q,u,hi,W):
    extra=47-u.total()
    if extra<0 or extra+len(u)<10:return 0
    sides=sorted(u.elements(),reverse=True)
    if any(j>(q//x)**3 for j,x in enumerate(sides,1)):return 0
    need=q**3-sum(x**3 for x in sides)
    if extra==0:return len(u) if not need else 0
    if not W:return 0
    candidates=sorted(set(W)-u.keys())
    for v in range(min(len(candidates),hi-len(u),extra),-1,-1):
        if len(u)+v<10:break
        lo=(extra-v)*W[0]**3+sum(x**3 for x in candidates[:v])
        top=(extra-v)*W[-1]**3+sum(x**3 for x in list(reversed(candidates))[:v])
        if lo<=need<=top:return len(u)+v
    return 0
@cache
def req(q):
    head,*rows=[list(map(int,s.split())) for s in (base/'rule16.txt').read_text().splitlines()]
    grid,r,*lengths=head
    assert q%grid==0 and lengths.pop()==len(rows) and len(lengths)==r
    raw={tuple(a+b for a,b in zip(row[:r],row[r:2*r])) for row in rows}
    return [Counter({x*q//grid:n for x,n in zip(lengths,t)if n}) for t in raw if not any(all(x<=y for x,y in zip(z,t)) for z in raw-{t})]
def expand(row,high,fix):
    q,i,hi,initial,P,W=decode(row)
    ds=[d for d in range(2,q+1)if not q%d]
    low={d:least(d) for d in ds}
    if fix:assert i==16 and q in (80,120)
    for pre in req(q) if fix else [Counter()]:
        if set(pre-initial)-set(W):continue
        root=initial|pre
        if fix and not upper(q,root,hi,W):continue
        original={d:47-sum(m for x,m in root.items() if x%d==0) for d in P}
        visited=set()
        work=[root]
        while work:
            u=work.pop()
            mark=frozenset(u.items())
            if mark in visited:continue
            visited.add(mark)
            if u.total()>47 or len(u)+47-u.total()<10:continue
            T={d:47-sum(m for x,m in u.items() if x%d==0) for d in ds}
            if any(T[d]<low[d] for d in ds):continue
            if any(sum(1 for x in u if x%d)>labels(d,T[d]) for d in [2,3] if d in T):continue
            allowed={x for x in W if all(x%d or T[d]!=low[d] for d in ds)}
            for d,p in P.items():
                lim=min(q,((1+p)*T[d]-1)//original[d])
                active=sorted((x for x in u if x%d),reverse=True)
                width=sum(active[:2]) if active else 0
                if width>lim or sum(u[x]*x**3 for x in active)>lim**3:break
                if any(x-x%d+d>lim or sum(u[t] for t in active if t>=x)>(lim//x)**3 for x in active):break
                allowed={x for x in allowed if not x%d or (x+(active[0] if active else 0)<=lim and x-x%d+d<=lim)}
            else:
                r=upper(q,u,hi,sorted(allowed))
                if r<10:continue
                for d in (2,3):
                    if d not in T or T[d]>(23 if d==2 else 24):continue
                    k=4 if d==2 else 5
                    if d==3:need=10 if T[d]<24 else 7
                    else:need=8 if high and T[d]<20 else 7 if T[d]<22 else 6
                    S=allowed|u.keys()
                    entries=[Counter({x:k}) if d==2 else Counter({x:k,2*x:1}) for x in S if x%d and (d==2 or 2*x in S)]
                    strong=[]
                    for v in entries:
                        c=v.copy();c[min(v)]=need
                        strong.append(c)
                    if any(v<=u for v in strong) or sum(v<=u for v in entries)>=2:continue
                    for a,b in combinations(entries,2):strong.append(a|b)
                    for w in strong:
                        if set(w-u)<=allowed:work.append(u|w)
                    break
                else:yield encode(q,i,r,u,P,sorted(allowed))
def compare(name,rows,high=False,fix=False):
    got={t for row in rows for t in expand(row,high,fix)}
    expected=set(read(name))
    print(name,len(rows),len(expected),len(got),len(expected-got),len(got-expected),flush=True)
    assert got==expected,(name,next(iter(expected-got),None),next(iter(got-expected),None))
first=pending('cap')
assert all(x[0]==47 for x in first)
left=Counter(first)-Counter(read('priority'))+Counter(pending('second'))
assert set(x[1] for x in left)=={48,56,60,72,80,90,96,120}
compare('ref',[r for r in left.elements() if r[1] in [48,56,60,90]])
compare('rr72',[r for r in left.elements() if r[1]==72])
for q in [120,80,96]:
    compare('hh'+str(q),[r for r in left.elements()if r[1]==q],True)
    if q!=96:compare('joined'+str(q),pending('hi'+str(q)),True,True)
