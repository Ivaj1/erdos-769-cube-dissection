"""Repeated cheap layers. Expand only the selected previously inconclusive supports."""
from multi2 import *
from collections import Counter
from itertools import combinations
def parse(line):
    it=iter(map(int,line.split()))
    K,Q,i,h,r=(next(it) for _ in range(5))
    u=Counter({next(it):next(it) for _ in range(r)})
    P={next(it):next(it) for _ in range(next(it))}
    W=[next(it) for _ in range(next(it))]
    assert list(it)==[] and len(u)==r
    return K,Q,i,h,u,P,W
def row(K,Q,i,h,u,P,W):
    return ' '.join(map(str,[K,Q,i,h,len(u),*(x for p in lo(u) for x in p),len(P),*(x for p in sorted(P.items()) for x in p),len(W),*W]))
def rangebound(K,Q,i,h,u,P,W):
    R=K-sum(u.values())
    V=Q**3-sum(x**3*n for x,n in u.items())
    if R<0 or V<R or not pack(Q,u):return 0
    if R==0:return len(u) if V==0 else 0
    if not W or R*W[-1]**3<V:return 0
    fresh=[x for x in W if x not in u]
    m=min(R,h-len(u),len(fresh))
    for a in range(m,-1,-1):
        if sum(x**3 for x in fresh[:a])+(R-a)*W[0]**3<=V<=sum(x**3 for x in fresh[len(fresh)-a:])+(R-a)*W[-1]**3:
            return a+len(u)
    return 0
def split(K,Q,i,h,U,P,W):
    ds=[d for d in range(2,Q+1)if Q%d==0]
    initial={d:K-sum(n for x,n in U.items() if x%d==0) for d in ds}
    tried=set()
    out=set()
    def visit(u):
        if lo(u) in tried:return
        tried.add(lo(u))
        R=K-sum(u.values())
        if R<0 or R+len(u)<10:return
        T={d:K-sum(n for x,n in u.items() if x%d==0) for d in ds}
        if any(T[d]<minimum(d) for d in ds):return
        if any(sum(1 for x in u if x%d)>max((n-lossfloor(n,d)for n in range(minimum(d),T[d]+1)),default=0)for d in [2,3]if d in T):return
        limits={d:min(Q,((p+1)*T[d]-1)//initial[d]) for d,p in P.items()}
        permitted=[x for x in W if all(x%d or T[d]>minimum(d) for d in ds)]
        for d,p in limits.items():
            a=0;z=0;b=0
            for x,n in lo(u):
                if x%d:
                    a+=n;z+=x**3*n
                    if a>(p//x)**3 or x+b>p or ((x+d-1)//d)*d>p:return
                    b=max(b,x)
            if z>p**3:return
            permitted=[x for x in permitted if not x%d or (x+b<=p and ((x+d-1)//d)*d<=p)]
        bound=rangebound(K,Q,i,h,u,P,permitted)
        if bound<10:return
        for d,lim,k in [(2,23,4),(3,24,5)]:
            if d not in T or T[d]>lim:continue
            req=(8 if T[d]<=19 else 7 if T[d]<=21 else 6)if d==2 else (10 if T[d]<=23 else 7)
            S=set(u)|set(permitted)
            xs=sorted(x for x in S if x%d and (d==2 or 2*x in S))
            def entry(x,c):
                return Counter({x:c}) if d==2 else Counter({x:c,2*x:1})
            if any(entry(x,req)<=u for x in xs) or sum(entry(x,k)<=u for x in xs)>=2:continue
            def test(v):
                if all(x in permitted for x in v-u):visit(u|v)
            for x in xs:test(entry(x,req))
            for x,y in combinations(xs,2):test(entry(x,k)|entry(y,k))
            return
        # Retaining the original p after increasing the committed stock is a relaxation.
        out.add(row(K,Q,i,bound,u,P,permitted))
    visit(U)
    return out
def pending(path):
    for s in open(path):
        yield s.strip().split(' ',1)[1]
def base():
    for s in pending('cap-pend.txt'):
        if int(s.split()[1]) in [48,56,60,72,80,96,120]:yield s
    yield from pending('second-pend.txt')
if __name__=='__main__':
    qs=list(map(int,argv[1:]))
    for q in qs:
        src=[s for s in base() if int(s.split()[1])==q]
        A=set()
        for s in src:A.update(split(*parse(s)))
        print(q,len(src),len(A),max([int(s.split()[3]) for s in A],default=0),file=__import__('sys').stderr)
        for s in sorted(A):print(s)
