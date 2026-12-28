"""All unoriented residues via degree recursion, rational inversion and translations."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import gcd, lcm, isqrt
from pathlib import Path
from sys import argv

if not __debug__: raise RuntimeError("Enable Python assertions")

def graphs(m,n):
    # Label vertices by nonincreasing degree. Peel the first vertex by
    # assigning the multiplicities of its edges to the later vertices.
    def go(d,edges,i):
        if len(d)==1:
            if d[0]==0: yield edges
            return
        if 2*max(d)>sum(d):return
        def allocate(j,balance,t):
            if j==len(d):
                if balance==0:
                    rem=[a-b for a,b in zip(d[1:],t)]
                    next_edges=edges+[(i,i+j+1) for j,k in enumerate(t) for _ in range(k)]
                    yield from go(rem,next_edges,i+1)
                return
            for w in range(max(0,balance-sum(d[j+1:])),min(balance,d[j])+1):
                yield from allocate(j+1,balance-w,t+[w])
        yield from allocate(1,d[0],[])
    for d in combinations_with_replacement(range(2,m+1),n):
        if sum(d)==2*m:
            yield from go(d[::-1],[],0)

def group(n,edges):
    # Take vertex zero as ground. Rational Gauss-Jordan, no determinant needed.
    a=[[F(0)]*(2*n) for _ in range(n)]
    for i in range(n):a[i][n+i]=F(1)
    for i,j in edges:
        if i:
            a[i-1][i-1]+=1
            a[i-1][j-1]-=1
            a[j-1][i-1]-=1
        a[j-1][j-1]+=1
    for i in range(n):
        d=a[i][i]
        if not d:return
        a[i]=[x/d for x in a[i]]
        for j in range(n):
            v=a[j][i]
            if i!=j and v:a[j]=[x-v*y for x,y in zip(a[j],a[i])]
    q=lcm(*(x.denominator for row in a for x in row[n:]))
    columns=[tuple(int(row[n+j]*q)%q for row in a) for j in range(n)]
    # Each column translates a reduced potential modulo 1.
    todo=[(0,)*n]; reached=set(todo)
    for v in todo:
        for w in columns:
            b=tuple((x+y)%q for x,y in zip(v,w))
            if b not in reached:
                reached.add(b);todo.append(b)
        if any(x>q//2 for x in v[:1]):continue  # global sign has identical unsigned differences
        z=(0,)+v
        if any(z[i]==z[j] for i,j in edges):continue
        den=gcd(q,*z)
        yield (q//den,*sorted(min((z[i]-z[j])%q,(z[j]-z[i])%q)//den for i,j in edges))

root=Path(argv[1])
reference={tuple(map(int,r.split())) for r in (root/'unsigned10.txt').read_text().splitlines()}
assert all(1000003%t for t in range(2,isqrt(1000003)+1))
assert 10**5<1000003
for m in range(4,11):
    got=set()
    for n in range(1,1+m//2):
        for e in graphs(m,n+1):
            got.update(group(n,e))
    assert got=={t[1:] for t in reference if t[0]==m}
    print('unsigned',m,len(got),'largest denominator',max(x[0] for x in got),flush=True)
