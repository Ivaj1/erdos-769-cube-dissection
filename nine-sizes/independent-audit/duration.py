"""Reconstruct all duration cones by successively slicing the orthant."""
from collections import Counter
from functools import cache
from math import gcd,ceil
from fractions import Fraction
from pathlib import Path
from sys import argv
if not __debug__:raise RuntimeError("Assertions required")

def read(p):
    return [tuple(map(int,r.split()))for r in (base/'reference'/p).read_text().splitlines()]
@cache
def cones(m,X,Y):
    # Start with coordinate rays, one for each distinct nonempty strip.
    n=len(X)+len(Y)
    rays=[tuple(int(i==j) for j in range(n)) for i in range(n)]
    for i in range(m):
        signs=tuple((v>>i)&1 for v in X)+tuple(-((v>>i)&1) for v in Y)
        groups=[[],[],[]]
        for r in rays:
            height=sum(v*w for v,w in zip(r,signs))
            groups[(height>0)-(height<0)].append((abs(height),r))
        candidates={v for _,v in groups[0]}
        for a,u in groups[1]:
            for b,v in groups[-1]:
                w=tuple(b*x+a*y for x,y in zip(u,v))
                g=gcd(*w)
                candidates.add(tuple(t//g for t in w))
        # For nonnegative null vectors extremality is equivalent to minimal
        # support. Any proper sub-support permits a positive subtraction.
        rays=[]
        masks=[]
        for r in sorted(candidates,key=lambda s:sum(bool(t)for t in s)):
            mask=sum((1<<i) for i,t in enumerate(r) if t)
            if not any(x&mask==x for x in masks):
                masks.append(mask);rays.append(r)
    def lengths(d,W):
        return tuple(sum(t for t,z in zip(d,W) if z>>j&1) for j in range(m))
    out=[]
    for r in rays:
        x,y=r[:len(X)],r[len(X):]
        v=lengths(x,X)
        assert v==lengths(y,Y)
        out.append((*v,sum(x),sum(y)))
    return tuple(sorted(out))
patterns={(6,3):([1]*5+[2],17),(7,4):([1]*4+[2]*3,22),
          (8,4):([1]*7+[3],30),(8,5):([1]*4+[2]*3+[3],30),(9,3):([1]*9,27)}
def run(stem,src,expected):
    orders=read(stem+'.txt')
    counts=(base/'logs'/(stem+'.log')).read_text().splitlines()
    rows=read(src+'.txt')
    assert len(counts)==len(rows)
    status=Counter();pos=0;boards=set()
    for row,meta in zip(rows,counts):
        m,f,*r=row
        a,b,k,visits,cut,*rest=map(int,meta.split()[:8])
        assert (a,b)==(m,f) and cut==rest[-1]==0
        for record in orders[pos:pos+k]:
            assert record[-2:]==(m,f)
            n=record[0];X=record[1:1+n];Y=record[2+n:-2]
            assert len(Y)==record[n+1]
            tags=sorted(r)
            for axis in X,Y:
                for v in axis:
                    assert sum(t for j,t in enumerate(tags) if (v>>j)&1)%f==0
                for j in range(m):
                    hits=[t for t,v in enumerate(axis) if v>>j&1]
                    assert hits and len(hits)==1+max(hits)-min(hits)
            assert all((x&y).bit_count()<=1 for x in X for y in Y)
            x,y=sorted(tuple(sorted(set(w)-{0}))for w in (X,Y))
            boards.add((m,f,x,y))
            gens=cones(m,x,y)
            vectors=[tuple(g[j] for g in gens) for j in range(m)]
            if any(not any(v) for v in vectors):status['zero']+=1;continue
            if any(tags[i]!=tags[j]and vectors[i]==vectors[j] for i in range(m) for j in range(i)):
                status['residue']+=1;continue
            assert len(gens)==1
            g=gens[0];s=sorted(g[:m])
            assert (s,ceil(sum(Fraction(max(g[-2:]),k) for k in s)))==patterns[m,f]
            assert sum(v*v for v in s)==f*f and max(g[-2:])==f
            status['homogeneous']+=1
        pos+=k
    assert pos==len(orders) and (pos,len(boards))==expected
    print(stem,pos,len(boards),sorted(status.items()))
if __name__=='__main__':
    base=Path(argv[1])
    run('pairs','surviving',(4116,590))
    run('pairs6','all6',(220,26))
    run('pairs9','s9',(6912,36))
