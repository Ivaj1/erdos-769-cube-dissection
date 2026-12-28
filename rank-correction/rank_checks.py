#!/usr/bin/env python3
"""Geometric and arithmetic controls for the rank correction. Standard library."""
from collections import Counter
from fractions import Fraction
from math import gcd
from itertools import product,combinations
from functools import cache
from pathlib import Path
import json

def check(ok,why):
    if not ok: raise ValueError(why)

def grid(m,s,offset=(0,0,0)):
    return [(s,tuple(a+i*s for a,i in zip(offset,v)))
            for v in product(range(m),repeat=3)]

def even(tile):
    s,p=tile
    return sum(i//s for i in p)%2==0

def cells(tile):
    s,p=tile
    return product(*(range(v,v+s) for v in p))

def units(q,large):
    used=set(c for tile in large for c in cells(tile))
    return large+[(1,c) for c in product(range(q),repeat=3) if c not in used]

def examples():
    # The four 3-cubes are the even octants. Put a 2-cube at the
    # lower corner of each odd octant and fill the rest by units.
    tiles=[(3 if even(t) else 2,t[1]) for t in grid(2,3)]
    yield "review-84",6,(3,2,1),(4,4,76),units(6,tiles)
    tiles=[t for t in grid(2,2) if even(t)]
    yield "two-36",4,(2,1),(4,32),units(4,tiles)
    large=[t for t in grid(2,4) if even(t)]
    medium=[c for t in grid(2,4) if not even(t) for c in grid(2,2,t[1])]
    yield "three-43a",8,(4,2,1),(4,31,8),units(8,large+medium[:-1])
    large=grid(2,4)[1:]
    medium=[t for t in grid(2,2) if even(t)]
    yield "three-43b",8,(4,2,1),(7,4,32),units(8,large+medium)

def rank(rows):
    basis={}
    for row in rows:
        v=list(map(Fraction,row))
        for i in range(len(v)):
            if not v[i]: continue
            if i not in basis:
                basis[i]=[x/v[i] for x in v]
                break
            v=[x-v[i]*y for x,y in zip(v,basis[i])]
    return len(basis)

def tiling(q,S,N,T):
    check(Counter(a for a,p in T)==dict(zip(S,N)),"counts")
    owner={}
    for num,t in enumerate(T):
        a,p=t
        check(len(p)==3 and a>0 and all(0<=x<=q-a for x in p),"bounds")
        for c in cells(t):
            check(c not in owner,"overlap")
            owner[c]=num
    check(len(owner)==q**3,"gap")
    return owner

def rows(q,S,N,T):
    owner=tiling(q,S,N,T)
    counts=[]
    paths=[]
    for axis in range(3):
        data=Counter()
        for u,v in product(range(q),repeat=2):
            col=[u,v]
            col.insert(axis,0)
            hits=set()
            for h in range(q):
                col[axis]=h
                hits.add(owner[tuple(col)])
            hist=Counter(T[m][0] for m in hits)
            data[tuple(hist[s] for s in S)]+=1
        check(sum(data.values())==q*q,"fibres")
        for j,s in enumerate(S):
            check(sum(r[j]*c for r,c in data.items())==N[j]*s*s,"projected mean")
        counts.append(data)

        # Enumerate the different count vectors of all paths in this axis.
        # Parallel edges with identical endpoints have the same size label.
        ends={x[axis] for _,x in T}|{q}
        edges={x:set() for x in ends}
        for s,x in T:
            edges[x[axis]].add((x[axis]+s,S.index(s)))
        @cache
        def extend(x):
            if x==q:return {(0,)*len(S)}
            out=set()
            for y,j in edges[x]:
                for tail in extend(y):
                    out.add(tuple(a+int(i==j) for i,a in enumerate(tail)))
            return out
        pp=extend(0)
        check(set(data)<=pp,"line missing from paths")
        check(all(sum(h*s for h,s in zip(r,S))==q and all(h<=n for h,n in zip(r,N))
                  for r in pp),"path constraints")
        paths.append(pp)
    L=set().union(*(set(d) for d in counts))
    P=set().union(*paths)
    check(rank(P)==len(S),"path rank")
    return L,P,counts

def alternate_lines(q,s,n):
    # Independent collinearity test by all pairs and a segment test. No ray gcd.
    num=tuple(i*a*a for i,a in zip(n,s))
    W=[h for h in product(*(range(min(i,q//a)+1) for i,a in zip(n,s)))
       if sum(x*y for x,y in zip(h,s))==q]
    results={(h,) for h in W if tuple(x*q*q for x in h)==num}
    if len(s)==2:return results
    for a,b in combinations(W,2):
        j=next(i for i in range(3) if a[i]!=b[i])
        t=Fraction(num[j]-q*q*a[j],q*q*(b[j]-a[j]))
        if not 0<t<1:continue
        if any(q*q*(x+t*(y-x))!=m for x,y,m in zip(a,b,num)):continue
        results.add(tuple(h for h in W if all((w-x)*(b[j]-a[j])==(y-x)*(h[j]-a[j])
                    for w,x,y in zip(h,a,b))))
    return results

def key(p):
    return p[0],tuple(p[1]),tuple(p[2])

def rank_one_from_sides():
    # A different enumeration. In lowest terms Y/Z=a/b has a^2<=2*45
    # because a^2 divides i*nZ. Try all coprime a>b directly. Allow every
    # k in 1..r initially and deduce the designated pivot by sorting.
    found=set()
    for a in range(2,10):
        for b in range(1,a):
            if gcd(a,b)>1:continue
            for i,j in [(1,1),(1,2),(2,1)]:
                t=i*a+j*b
                for k in range(1,46):
                    g=gcd(k,t)
                    x,y,z=t//g,k*a//g,k*b//g
                    if x==y or x==z:continue
                    s=tuple(sorted((x,y,z),reverse=True))
                    A,B,C=s
                    # r>3 imposes r<=k+3-i-j. r<=3 gives no extra test.
                    for r in range(max(k,2),min(45,max(3,k+3-i-j))+1):
                        q=r*x
                        if A+B>q or q>=min(4*A,9*B) or max(d for d in s if q%d==0)!=x:continue
                        for ny in range(1,46):
                            nz,rem=divmod(j*a*a*ny,i*b*b)
                            if rem or ny+nz>46:continue
                            nx,rem=divmod(q**3-ny*y**3-nz*z**3,x**3)
                            if rem or nx<1 or nx+ny+nz>47:continue
                            mul={x:nx,y:ny,z:nz}
                            n=tuple(mul[d] for d in s)
                            if x==C and nx<r:continue
                            if any(sum(mul[d] for d in s if d>=u)>(q//u)**3 for u in s):continue
                            if sum(d*d*mul[d] for d in s)<2*q*q:continue
                            found.add((q,s,n))
    return found

def main():
    report=json.loads(Path("straight.json").read_text())
    saved=json.loads(Path("../three-sizes/independent/results.json").read_text())
    first=json.loads(Path("../three-sizes/results.json").read_text())
    check(saved["E"]["candidates"]==report["two"],"projected pair discrepancy")
    check(set(map(key,report["one"]))<=set(map(key,report["two"])),"new rank-one row")
    check(saved["P2"]==report["P2"],"two sizes")
    check({key(p) for p in report["one"]}=={
        (8,(4,2,1),(7,4,32)),(9,(4,3,1),(3,19,24))},"projected rank-one list")
    check(rank_one_from_sides()==set(map(key,report["one"])),"alternative square-ratio enumeration")
    print("Both projected rank-one enumerations agree.")
    tables={}
    expected=set()
    for d,group in ((2,report["P2"]),(3,saved["D"]["candidates"])):
        calc={(key(p),line) for p in group for line in alternate_lines(*key(p))}
        obs={(key(p),tuple(map(tuple,L))) for p,L,z in report["deficient"+str(d)]}
        check(calc==obs,"pair method against larger candidate set")
        for p,L,z in report["deficient"+str(d)]:
            if z=="witness required":expected.add(key(p))
        tables[d]=len(calc)
    print("Pair test on D and ray test on union agree",tables)
    print("At 47 before geometric deficiency exclusions",
          [p for p,L,z in report["deficient3"] if sum(p[2])==47])
    cases=[]
    actual=set()
    for name,q,s,n,T in examples():
        L,P,C=rows(q,s,n,T)
        print(name,q,s,n,"ranks",rank(L),rank(P))
        print("  line types",sorted(L),"paths",sorted(P))
        print("  axis frequencies",[sorted(h.items()) for h in C])
        check(rank(L)==len(s)-1,"not deficient")
        if name=="review-84":
            check(L=={(1,1,1),(1,0,3)} and (2,0,0) in P-L,"review example")
        else:
            actual.add((q,s,n))
        if name=="three-43b":
            check(rank(h[1:] for h in L)==1 and rank(h[1:] for h in P)==2,
                  "projected-rank regression")
            check((1,2,0) in P-L and (1,1,2) in L,"required mixed path")
        if name=="two-36":
            check(L=={(1,2)} and (2,0) in P-L,"two sizes")
        wrong=T.copy()
        idx=next(i for i,t in enumerate(wrong[1:],1) if t[0]==wrong[0][0])
        wrong[idx]=wrong[0]
        try:tiling(q,s,n,wrong)
        except ValueError as e:check(str(e)=="overlap","control failure")
        else:raise ValueError("missed overlap")
        cases.append(dict(name=name,Q=q,sides=s,multiplicities=n,tiles=T,
                          lines=[sorted(h.items()) for h in C],paths=sorted(P)))
    check(actual==expected,"geometric controls do not match")
    Path("rank-witnesses.json").write_text(json.dumps(cases,separators=(",",":"))+"\n")
    expected_all={key(p) for k in ("P1","P2","P3") for p in saved[k]}
    for label,group in [("audit",first["certificates"]),("verify",saved["witnesses"])]:
        check({key(w["profile"]) for w in group}==expected_all,"profile disagreement")
        deficient=[]
        for w in group:
            q,s,n=key(w["profile"])
            L,P,C=rows(q,s,n,w["tiles"])
            if rank(L)<len(s):
                check((q,s,n) in actual,"unseen rank deficit")
                deficient.append((q,s,n))
        print(label,len(group),"checked geometric witnesses. Deficient placements",deficient)
    check(not any(sum(p[-1])==47 for p in expected_all),"47 encountered")
    print("Distinct totals",sorted({sum(p[-1]) for p in expected_all}))
    print("Geometric and arithmetic controls passed.")

if __name__=="__main__":
    main()
