"""Independent last-batch check using modular kernel vectors and integer lifts."""
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import gcd, isqrt, prod
from pathlib import Path
import re
import sys

if not __debug__:
    raise RuntimeError("Assertions required")

def det(A):
    if len(A)==1:
        return A[0][0]
    return sum(a*((-1)**j)*det([r[:j]+r[j+1:] for r in A[1:]])
               for j,a in enumerate(A[0]) if a)

def primitive(V,D):
    # Exhaust all residues in the kernel by meeting in the middle.
    # Stop on any primitive generator. The kernel has order D.
    h=len(V)//2
    tab={}
    for a in product(range(D),repeat=h):
        key=tuple(sum(x*y for x,y in zip(r,a))%D for r in V)
        tab.setdefault(key,[]).append(a)
    for b in product(range(D),repeat=len(V)-h):
        key=tuple(-sum(x*y for x,y in zip(r[h:],b))%D for r in V)
        for a in tab.get(key,()):
            if gcd(D,*a,*b)==1:
                return a+b

def row_possible(T,m,h):
    return h*h<=T and (h==m or (m-h)**3<(T-h*h)**2)

def score(V,d,b,T,rows):
    v=primitive(V,d)
    if not v:
        return 0
    # Enumerate all extra copies (b gives the componentwise minimum).
    area=False
    for extra in range(11-sum(b)):
        m=sum(b)+extra
        if m**3>T*T or not all(row_possible(T,m,sum(r)) for r in V):
            continue
        for js in combinations_with_replacement(range(len(b)),extra):
            stock=[a+js.count(j) for j,a in enumerate(b)]
            S=sum(x*x*n for x,n in zip(v,stock))
            if S%(d*gcd(d,*(2*x*n for x,n in zip(v,stock)))):
                continue
            area=True
            lines=[r for r in rows if row_possible(T,m,sum(r))
                   and all(x<=u for x,u in zip(r,stock))
                   and sum(x*y for x,y in zip(r,v))%d==0]
            feasible=True
            for i in range(len(v)):
                if not any(r[i] for r in lines):
                    feasible=False
                    break
                for j,n in enumerate(stock):
                    y=min(r[j] for r in lines if r[i])
                    if 2*y>n+(i==j) or (i<j and 2*y>=n):
                        feasible=False
                        break
            if feasible:
                return 3
    return 2 if area else 1

def last(e,L):
    T=31+e
    R=sorted((r for r in product(range(6),repeat=e) if 1<=sum(r)<=5),key=sum)
    hi=0
    buckets=[0]*4
    for ix in combinations(range(len(R)-1),e-1):
        if sum(R[ix[0]])>3:
            break
        V=[R[i] for i in ix]
        if any(sum(a)**2+sum(b)**2>T and not any(x*y for x,y in zip(a,b))
               for a,b in combinations(V,2)):
            continue
        # Cofactors only for fast determinant evaluation. Kernel vectors
        # below are computed directly by simultaneous modular equations.
        c=[(-1)**j*det([r[:j]+r[j+1:] for r in V]) for j in range(e)]
        for r in R[ix[-1]+1:]:
            d=abs(sum(x*y for x,y in zip(r,c)))
            if d<=L or d*d*e**e>T**e:
                continue
            if any(sum(a)**2+sum(r)**2>T and not any(x*y for x,y in zip(a,r)) for a in V):
                continue
            A=V+[r]
            b=list(map(max,zip(*A)))
            if sum(b)**3>T*T or not all(row_possible(T,sum(b),sum(a)) for a in A):
                continue
            hi=max(hi,d)
            level=score(A,d,b,T,R)
            buckets[level]+=1
            assert level<3,(A,b,d)
    assert hi<=2*L
    print("Batch",e,"largest determinant",hi,"above threshold",sum(buckets),
          "primitive",sum(buckets[1:]),"area",sum(buckets[2:]),"left",buckets[3],flush=True)
    return hi,sum(buckets),sum(buckets[2:])

def clipped():
    boxes=[b for b in combinations_with_replacement(range(1,7),5) if sum(b)<=10 and prod(b)>18]
    assert boxes==[(1,2,2,2,3),(2,2,2,2,2)]
    for b in boxes:
        V=[r for r in product(*(range(a+1) for a in b))
           if 0<sum(r)<=4 and sum(0<x<y for x,y in zip(r,b))<=int(sum(r)==4)]
        high=0
        for ix in combinations(range(len(V)-1),4):
            c=[(-1)**j*det([V[i][:j]+V[i][j+1:] for i in ix]) for j in range(5)]
            for r in V[ix[-1]+1:]:
                high=max(high,abs(sum(x*y for x,y in zip(r,c))))
        assert high==64
        print("Clipped box",b,len(V),"nonzero vertices, determinant at most",high,flush=True)

@cache
def small_bounds(e):
    # A conservative cost threshold for each possible determinant.
    table=[0]*48
    R=[r for r in product(range(7),repeat=e) if 0<sum(r)<=6]
    for V in combinations(R,e):
        if min(map(sum,V))>3:continue
        m=sum(map(max,zip(*V)))
        T=0
        while T*T<m**3:T+=1
        for h in map(sum,V):
            while T<h*h or (T-h*h)**2<(m-h)**3:T+=1
        for a,b in combinations(V,2):
            if not any(x*y for x,y in zip(a,b)):T=max(T,sum(a)**2+sum(b)**2)
        if T<=47:table[T]=max(table[T],abs(det(V)))
    return table

def prefixes(ref):
    starts={}
    for line in (ref/'tri.txt').read_text().splitlines():
        q,area,*r=map(int,line.split())
        key=(q,*r[::2])
        starts[key]=min(starts.get(key,47),sum(r[1::2]))
    seen=set()
    broad=fine=0
    for suffix in 'abc':
        for line in (ref/('g7'+suffix+'.log')).read_text().splitlines():
            if not line.startswith('anchor '):continue
            a=tuple(map(int,line.split()[2].strip('(),').split(',')))
            assert a not in seen and a[0]<4*a[1] and a[0]<9*a[2]
            seen.add(a)
            base=len(a)-1
            assert starts[a]==int(line.split()[4])
            hi={int(i):int(q) for i,q in re.findall(r'(\d+)=\d+/(\d+)',line)}
            assert set(hi)==set(range(base,8)) and hi[base]==a[0]
            for i,q in hi.items():
                T=47-starts[a]-(i-base); e=8-i
                d=min(3*6**(e-1),isqrt(T**e//e**e))
                if e in (2,3):d=min(d,max(small_bounds(e)[:T+1]))
                broad=max(broad,d*q)
                if a==(4,2,1):d=min(d,[0,3,6,18,36,108,234][e])
                fine=max(fine,d*q)
    assert seen==set(starts)-{(2,1),(3,1)} and (broad,fine)==(2736,1296)
    print("All 16 nonuniform supports, preliminary and refined maxima",broad,fine)

assert [last(e,L) for e,L in [(2,6),(3,18),(4,36)]]==[(12,21,0),(36,634,6),(52,2048,0)]
clipped()
prefixes(Path(sys.argv[1]))
