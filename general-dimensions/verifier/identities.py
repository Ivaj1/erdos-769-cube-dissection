"""Compare independent orders and full labelled matches and check endpoint equations."""
import ast, json, sys
from math import factorial, prod
from collections import Counter
from pathlib import Path
from fractions import Fraction as F

if not __debug__:
    raise RuntimeError("Enable assertions")
base, here=map(Path,sys.argv[1:])
def files(name):
    return (here/name).read_text().splitlines()
def normalize(entry):
    E,p,r,Y,A=entry
    return tuple(E),p,tuple(r),tuple(Y),tuple(sorted(sum(1<<i for i in v) for v in A))
def decode(s):
    n,h,p,*data=map(int,s.split())
    E=tuple(zip(data[:2*n:2],data[1:2*n:2]))
    Y=tuple(data[2*n:2*n+h])
    r=tuple(data[2*n+h:3*n+h])
    M=tuple(data[3*n+h:])
    assert len(r)==len(E)==n and len(M)==len(set(M))
    assert r[0]==1 and all((Y[b]-Y[a])%p==t and 0<t<p for (a,b),t in zip(E,r))
    return E,p,r,Y,M

source=(base/'sieve.txt').read_text().splitlines()
expected=[normalize(ast.literal_eval(l)) for l in source if l.startswith('((')]
new=list(map(decode,files('fresh.txt')))
assert len(expected)==len(set(expected))==len(new)==63 and set(new)==set(expected)
assert files('stats.txt')==source[1:8]
translate=[expected.index(z) for z in new]
def weight(z):
    return prod(factorial(k) for k in Counter(z[0]).values())
def number(e):return e[0]*10+e[1]
def identify(i,j,f):
    E=expected[i][0];G=expected[j][0]
    return i,j,tuple(sorted(100*number(e)+number(G[v]) for e,v in zip(E,f)))
coverage={}
for row in files('hits.txt'):
    a,b,m,*sig=map(int,row.split())
    i,j=translate[a],translate[b]
    key=i,j,tuple(sig)
    assert len(sig)==len(set(sig))==len(expected[i][0])
    assert key not in coverage and m==weight(expected[i])*weight(expected[j])
    coverage[key]=m
assert len(coverage)==1268 and sum(coverage.values())==1133120

# Use endpoint potentials instead of consecutive rank gaps. A difference e_b-e_a
# sums exactly the gaps from a to b-1. Each rank variable is free here.
def row(edge,h):
    a,b=edge
    return [int(j==b)-int(j==a) for j in range(h)]
def annihilates(rows,coeff,target):
    return all(sum(x*y for x,y in zip(c,coeff))==t for c,t in zip(zip(*rows),target,strict=True))
def directions(rows):
    # Generate an exact parametrization of the common real kernel by
    # restricting a basis one row at a time, without a numerical threshold.
    dim=len(rows[0])
    basis=[[F(i==j) for j in range(dim)] for i in range(dim)]
    for r in rows:
        val=[sum(t*x for t,x in zip(r,b)if t) for b in basis]
        lead=next((i for i,v in enumerate(val) if v),None)
        if lead is None:continue
        pivot=basis.pop(lead)
        c=val.pop(lead)
        for k,v in enumerate(val):
            if v:
                basis[k]=[a-v*b/c for a,b in zip(basis[k],pivot)]
    return basis
classes=Counter()
for record in (base/'certs.jsonl').read_text().splitlines():
    i,j,f,a,b,k,coef=json.loads(record)
    assert 0<=i<len(expected) and 0<=j<len(expected)
    E,p,r,Y,_=expected[i]
    G,u,t,Z,_=expected[j]
    n=len(E)
    assert p==u and n==len(G)==len(coef) and sorted(f)==list(range(n))
    assert 0<=a<n and 0<=b<n and r[a]!=r[b]
    assert all((t[f[z]]-t[f[0]]*r[z])%p==0 for z in range(n))
    assert all(type(v) is int for v in [k,*coef]) and k>0
    X=[row(e,len(Y)) for e in E]
    A=[x+[-y for y in row(G[l],len(Z))]for x,l in zip(X,f)]
    target=[k*(x-y)for x,y in zip(X[a],X[b])]+[0]*len(Z)
    assert any(target) and annihilates(A,coef,target)
    # Mutation control. A nonempty row cannot disappear by changing one coefficient.
    assert not annihilates(A,[coef[0]+1]+coef[1:],target)
    D=directions(A)
    assert D and all(sum(t*x for t,x in zip(target,d)if t)==0 for d in D)
    classes[n,p]+=coverage.pop(identify(i,j,f))
assert not coverage
print('All 63 axis records agree, including all masks and translated residues.')
print('1268 endpoint identities and exact kernels verified, 1268 mutations rejected.')
print('Labelled matches',sorted(classes.items()),'total',sum(classes.values()))
