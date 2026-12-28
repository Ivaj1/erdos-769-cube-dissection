#!/usr/bin/env python3
"""Small, optional refinement of the denominator bound using the reduced Laplacian."""
from math import gcd
from pathlib import Path
from functools import lru_cache
def exponent(weights):
    # G is the reduced Laplacian. Append I and eliminate without fractions.
    a=len(weights)-1
    mat=[[(sum(weights[i]) if j==i else -weights[i][j]) for j in range(a)] +
         [int(i==j) for j in range(a)] for i in range(a)]
    previous=1
    for k in range(a):
        row=mat[k]
        p=row[k]
        # Positive semidefiniteness makes a zero leading pivot singular.
        if not p:return 0
        assert p>0
        for i,v in enumerate(mat):
            if i==k:continue
            for j in range(k+1,2*a):
                z=v[j]*p-row[j]*v[k]
                assert z%previous==0
                v[j]=z//previous
        previous=p
    # Verify the computed right block is the numerator of an inverse.
    adj=[v[a:] for v in mat]
    for i in range(a):
        for j in range(a):
            assert sum(weights[i])*adj[i][j]-sum(weights[i][l]*adj[l][j] for l in range(a))==p*(i==j)
    return p//gcd(p,*(x for row in adj for x in row))
def multigraphs(n,m):
    # Row i fixes the multiplicities of (i,j) with j>i and hence degree i.
    # A vertex of degree one would contradict the positive circulation.
    g=[[0]*n for _ in range(n)]
    def rows(i,deg):
        if i==n-1:
            if deg[i]==0:yield g
            return
        if sum(deg[i:])<2*max(deg[i:]):return
        def extend(j):
            if j==n:
                if deg[i]==0:yield from rows(i+1,deg)
                return
            lo=deg[i] if j==n-1 else 0
            for k in range(lo,min(deg[i],deg[j])+1):
                g[i][j]=g[j][i]=k
                deg[i]-=k
                deg[j]-=k
                yield from extend(j+1)
                deg[i]+=k
                deg[j]+=k
        yield from extend(i+1)
    def degrees(d,rem):
        if len(d)==n:
            if rem==0:yield from rows(0,d)
            return
        for v in range(d[-1] if d else 2,min(m,rem//(n-len(d)))+1):
            yield from degrees(d+[v],rem-v)
    yield from degrees([],2*m)
def main():
    dsets={4:{2}}
    if not __debug__:raise RuntimeError('Assertions required')
    h={4:2}
    for m in range(5,12):
        dsets[m]=set()
        stats=[]
        for a in range(1,1+m//2):
            ex=[exponent(g) for g in multigraphs(a+1,m)]
            stats.append((len(ex),max(ex)))
            for j in set(ex):dsets[m].update(d for d in range(2,j+1) if j%d==0)
        h[m]=max(t[1] for t in stats)
        print(m,stats)
    print("H",h)
    @lru_cache(None)
    def F(n):
        if n<8:return 1
        return max(h[m]*F(j) for m in h if m**3<=n*n for j in range(n-m+1))
    rows=[(q,sum(t[1::2])) for q,area,*t in (map(int,line.split()) for line in Path("tri.txt").read_text().splitlines())]
    assert min(n for q,n in rows)>=7 and max(q for q,n in rows)<=12
    def compute(ds):
        sets=[{1} for _ in range(41)]
        for n in range(8,41):
            for m,dd in ds.items():
                if m**3<=n*n:sets[n]|={d*x for d in dd for x in sets[n-m]}
            assert sets[n-1]<=sets[n]
        a={q*x for q,k in rows if q!=2 for x in sets[47-k]}
        b={2*q*x for q,k in rows if k<=40 for x in sets[40-k]}
        print("Ds",list(map(len,ds.values())))
        print("other",len(a),max(a),"halves",len(b),max(b),"extra",len(b-a))
        print("Q>=16",sum(x>=16 for x in a|b),"Q 16..1296",sum(16<=x<=1296 for x in a|b))
        return a|b
    baseline=compute(dsets)
    dd={m:set() for m in range(4,11)}
    for ln in open("rank.txt"):
        m,f,*xs=map(int,ln.split())
        if m!=5:dd[m].add(f)
    stronger=compute(dd)
    assert stronger<=baseline
    print("denominators",dd)
    Path("grid.txt").write_text("".join(f"{t}\n" for t in sorted(stronger)))
if __name__=="__main__":main()
